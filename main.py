from tkinter import *
import numpy as np
import time
from PIL import Image, ImageTk
import re
import sys
WIDTH = 1001
HEIGHT = 1001
RATIO = 0.5 #ASCII karaktärer är dubbelt så höga som breda, denna används då man renderar med ascii mode för att få bättre 

def clamp(x):
    return int(max(0, min(x, 255)))


def rgb_to_hex(C):
    r, g, b = C
    return "#{:02x}{:02x}{:02x}".format(clamp(r), clamp(g), clamp(b))


def no_sphere(factor,z):
    if z == 0:
        factor = 0
    return factor
no_sphere_vector = np.frompyfunc(no_sphere, 2, 1) # Här definierar vi en ufunc för att effektivt kunna sätta ljusstyrkan på de punkter som inte är på sfären till 0
# https://www.w3schools.com/python/numpy/numpy_ufunc_create_function.asp


class Sphere:
    """
    sphere calculates and stores the data needed to render the sphere when running
    """
    #GRAYSCALE = " .-+*M"
    #GRAYSCALE = "@%#*+=-:. "
    GRAYSCALE = " .:-=+*#%@"

    def __init__(self, radius = 25, L = np.array([0, 0, 1]), ratio = RATIO, ascii_mode = False):
        """
        Creates a sphere by calling the calculate_points and calculate_brightness methods. If no parameters are givet it automatically initializes a sphere with radius 25.

        :param radius: The radius of the sphere
        :type radius: int
        :param color: RGB representation of the desired color
        :type color: tuple(int, int, int)
        """

        self.L = L * radius
        self.brightness_factor = 1

        if ascii_mode:
            if ratio: 
                self.ratio = float(ratio)
            else:
                self.ratio = RATIO
        else:
            self.ratio = 1
        self.radius = int(radius)
        self.calculate_points()
        self.calculate_brightness()

    def calculate_points(self): # https://www.youtube.com/watch?v=JoZJuCsHJhE
        """Calculates the (x, y, z) coordinates on the sphere"""

        x = np.arange(-self.radius, self.radius + 1, 1, dtype=int)
        xx, yy = np.meshgrid(x, x)
        xx = xx.reshape(-1)
        yy = yy.reshape(-1)

        z = np.maximum(0, self.radius**2 - xx**2 - (yy/self.ratio)**2)
        z = np.sqrt(z)
        coord_array = np.vstack((xx, yy, z)).T
        self.coords = coord_array

    def recaculate(self):
        self.calculate_points()
        self.calculate_brightness()

    def change_radius(self, new_radius):
        new_radius = int(new_radius)
        scaling = self.radius / new_radius
        self.radius = int(new_radius)
        self.change_L(self.L[:2] / scaling)
        self.recaculate()

    def change_ratio(self, new_ratio):
        self.ratio = float(new_ratio)
        self.recaculate()

    def change_L(self, new_L):
        z_squared = self.radius**2 - new_L[0]**2 - new_L[1]**2
        if z_squared >= 0:
            self.L = np.array([new_L[0], new_L[1], np.sqrt(z_squared)])
            self.recaculate()
            return self.L
        else:
            return None

    def change_brightness_factor(self, new_brightness_factor):
        self.brightness_factor = new_brightness_factor
        self.recaculate()

    def calculate_brightness(self):
        """
        Calculates the brightness of each point on the sphere with the light source propagating in the directoin of L

        :param L: direction of the propagatoin of the lightsource
        :type L: array
        :param I: Intensity of the light source
        :type I: float
        """
        normals = np.array([coord[:3] for coord in self.coords])
        normalizing_factor = 1 / self.radius**2
        factors = np.maximum(0, normals @ self.L) * normalizing_factor * self.brightness_factor
        factors = no_sphere_vector(factors, self.coords.T[2])
        self.coords = np.vstack((self.coords.T, factors)).T

    def calc_val(self, x):
        val  = np.minimum(abs(x * len(self.GRAYSCALE)), len(self.GRAYSCALE) - 1)
        return val

    def render_ascii(self):
        lst = []
        coords = self.calc_val(self.coords[:, 3])
        row_length = 2*self.radius + 1
        coords = coords.reshape(row_length, row_length)
        for row in coords:
            lst.append("".join([self.GRAYSCALE[int(index)] for index in row]))
        return lst

    def render_image(self):
        C = np.broadcast_to([0,0,255], ((2*self.radius + 1)**2, 3))
        self.colors = np.minimum(255,np.multiply(C, self.coords[:,3,None]).reshape(2*self.radius + 1, 2*self.radius + 1, 3)).astype(np.uint8)
        return Image.fromarray(self.colors)


class Session:

    def __init__(self, radius):

        self.sphere = Sphere(radius, ascii_mode=True)
        self.picture = self.sphere.render_ascii()

    def set_values(self, args):
        match args:
            case [x, None, None, None] if type(x) == str:
                self.sphere.change_ratio(args[0])
            case [None, x, None, None] if type(x) == str:
                self.sphere.change_radius(args[1])
            case [None, None, x, y] if type(x) == str and type(y) == str:
                check = self.sphere.change_L(np.array(args[2:], dtype = float))
                if check is None:
                    print("This coordinate doesn't exist on the sphere. The lightsource remains unchanged.")
                else:
                    print(f"Lightsource changed to: ({check[0]}, {check[1]}, {round(check[2], 1)})")

        self.picture = self.sphere.render_ascii()

    def render(self):
        for row in self.picture:
            print(row)

    def save_fig(self, filename):
        try:
            with open(filename, "w") as f:
                for row in self.picture:
                    f.write(row + "\n")
        except:
            raise RuntimeError(f"Kunde inte spara figuren tll {filename}")

    def info():
        print("information")

r"""
regex crash course:

'^': I början av en sträng betyder att början av input måste matcha
'\s+': matchar godtyckligt antal mellanslag
'\d+': matchar tal, (?:\.\d+)? om man vill ha en float
'\S+': matchar godtyckligt antal tecken som inte är mellanslag
'?': betyder att en matchning är frivillig (matchning krävs ej för att det ska vara ett giltigt kommando)
'(ord1|ord2|ord3)': kollar om något av orden matchar
"""
# https://docs.python.org/3/library/re.html#re.compile

def parse(prompt):

    COMMANDS = [
        ("render", r"^render$"),
        ("set", r"^set\s+(?:ratio\s+(\d+(?:\.\d+)?)|radius\s+(\d+)|lightsource\s+\((-?\d+),(-?\d+)\))$"),
        ("info", r"^info$"),
        ("save_fig", r"^save\s+figure\s+as\s+(\S+)$"),
        ("quit", r"^quit$"),
    ]
    for name, pattern in COMMANDS:
        match = re.match(pattern, prompt, re.IGNORECASE)
        if match:
            return name, match.groups()

    print("Kommandot finns inte.")
    return None, None

def execute(command, session): # https://www.geeksforgeeks.org/python/switch-case-in-python-replacement/
    switcher = {
        "render": session.render,
        "set": session.set_values,
        "save_fig": session.save_fig,
        "info": session.info,
        "quit": sys.exit,
    }
    try:
        switcher.get(command[0], lambda: "unknown")(command[1])
    except:
        switcher.get(command[0], lambda: "unknown")()

class GUI(Tk):
    """GUI stores the data needed to display the graphical user interface."""

    MIN_WIDTH = None
    MIN_HEIGHT = None

    def __init__(self, radius):
        """
        Creates a graphical user interface ready to be used.

        :param min_size: the minimal aspect ratio
        :type min_size: tuple(width, height)
        :param aspect_ratio: desired aspect ratio for the window
        :type aspect_ratio: str(widthxheight)
        """

        super().__init__()
        self.title("Belysning av sfär")

        self.radius = radius
        self.sphere = Sphere(radius)
        self.sphere.change_L(np.array([214,183]))

        self.radius_slider = DoubleVar()
        self.brightness_slider = DoubleVar()
        self.slider(self.radius_slider, 100, 500, (2,4))
        self.slider(self.brightness_slider, 1, 500, (1,4)) # Om man vill kan man sätta max till över 100 vilket är roligt

        self.update_button = Button(self, text = "Uppdatera sfär", command = self.reinit, bg = "blue").grid(row = 3, column = 4)
        self.save_button = Button (self, text = "Spara bilden som jpg", command = self.save_fig, bg = "green").grid(padx = 20, pady = 20, row = 4, column = 4)

        self.text = Text(self, height = 1, width = 52)
        self.text.grid(padx = 10, pady = 10, row = 5, column = 4)

        self.canvas = Canvas(self, width = WIDTH, height = HEIGHT, bg = 'black')
        self.canvas.grid(row = 3, column = 3)
        self.canvas_img_id = None

        self.update_image()

        self.canvas.bind("<Button-1>", self.getcoord)

        self.mainloop()

    def update_image(self):
        self.imgPIL = self.sphere.render_image() # Vi har kvar denna för att kunna spara bilden som jpg
        self.imgTk = ImageTk.PhotoImage(self.imgPIL, master = self.canvas)

        if self.canvas_img_id is None:
            self.canvas_img_id = self.canvas.create_image(0,0,anchor = NW, image = self.imgTk)
        else:
            self.canvas.itemconfig(self.canvas_img_id, image = self.imgTk)

    def reinit(self):
        self.sphere.change_brightness_factor(float(self.brightness_slider.get())/100)
        self.sphere.change_radius(int(self.radius_slider.get()))
        self.update_image()
    
                

    def slider(
        self, variable, min, max, grid_location):  # https://python-course.eu/tkinter/sliders-in-tkinter.php
        """
        Add a slider with a specific lable at the desired position

        :param label: the label of the slider
        :type label: str
        :param position: (x,y) position in the window
        :type position: array
        :param interval: min and max value of the slider
        :type interval: array
        """
        slider = Scale(self, from_ = min, to = max, variable= variable, orient = HORIZONTAL, length=500)
        slider.grid(row = grid_location[0], column = grid_location[1])
        return slider
        


    def getcoord(
        self, event
    ):  # https://stackoverflow.com/questions/69533396/python-tkinter-get-mouse-coordinates-as-global-variables-on-click-on-canvas
        """
        This method gets the coordinate of the mouse on a triggered event. We can set the event to mouse click 1 when initializing the object.
        When the event is triggered we also need to update the calculated brightness.

        :param event:
        :type event: event
        """
        self.lightsource = np.array([event.x, event.y]) - self.sphere.radius # Ty vi adderar ju radien tidigare för att skifta koordinatsystemet
        self.sphere.change_L(self.lightsource)
        self.update_image()



    def save_fig(self, filename = "sphere"):
        """
        save the picture to a file with specified filename

        :param filename: name of the save picture
        :type filename: str
        """
        text_input = self.text.get("1.0", "end-1c").split() # https://stackoverflow.com/questions/14824163/how-to-get-the-input-from-the-tkinter-text-widget
        
        if text_input:
            self.imgPIL.save(f"{text_input[-1]}.jpg") # Vi tar bara det sista ordet användaren skriver in
        else:
            self.imgPIL.save(f"{filename}.jpg")






def main1():
    GUI(500)





def main2():
    session = Session(25)
    while True:
        execute(parse(input(">>")), session)


if __name__ == "__main__":
    main1()

