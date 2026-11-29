from tkinter import *
import numpy as np
import math
import colorsys
import time

WIDTH = 1000
HEIGHT = 1000


def clamp(x):
    return int(max(0, min(x, 255)))


def rgb_to_hex(C):
    r, g, b = C
    return "#{:02x}{:02x}{:02x}".format(clamp(r), clamp(g), clamp(b))


class Sphere:
    """
    sphere calculates and stores the data needed to render the sphere when running
    """

    def __init__(self, radius: int):
        """
        Creates a sphere by calling the calculate points method.

        :param radius: The radius of the sphere
        :type radius: int
        :param color: RGB representation of the desired color
        :type color: tuple(int, int, int)
        """
        self.radius = radius
        self.calculate_points()
        self.calculate_brightness(
            np.array([0, 0, radius]),
        )

    def calculate_points(self):
        """Calculates the (x, y, z) coordinates on the sphere"""

        y = np.linspace(-self.radius, self.radius, 2 * self.radius, dtype=int)
        x = np.linspace(-self.radius, self.radius, 2 * self.radius, dtype=int)
        coords = []
        for xi in x:
            for yj in y:
                if self.radius**2 > xi**2 + yj**2:
                    coords.append(
                        [
                            xi,
                            yj,
                            np.sqrt(self.radius**2 - xi**2 - yj**2),
                        ]
                    )
                else:
                    pass
        self.coords = coords

    def calculate_brightness(self, L):
        """
        Calculates the brightness of each point on the sphere with the light source propagating in the directoin of L

        :param L: direction of the propagatoin of the lightsource
        :type L: array
        :param I: Intensity of the light source
        :type I: float
        """
        normals = np.array([coord[:3] for coord in self.coords])
        normalizing_factor = 1 / self.radius**2
        factors = np.maximum(0, normals @ L) * normalizing_factor
        for coord, factor in zip(self.coords, factors):
            coord.append(factor)


class Session:
    GRAYSCALE = "M*+-. "

    def __init__(self, radius):
        self.sphere = Sphere(radius)

    def render(self):

        pass


class GUI:
    """GUI stores the data needed to display the graphical user interface."""

    MIN_WIDTH = None
    MIN_HEIGHT = None

    def __init_(self, title="Belysning av klot", min_size=(MIN_WIDTH, MIN_HEIGHT)):
        """
        Creates a graphical user interface ready to be used.

        :param min_size: the minimal aspect ratio
        :type min_size: tuple(width, height)
        :param aspect_ratio: desired aspect ratio for the window
        :type aspect_ratio: str(widthxheight)
        """
        pass

    def slider(
        self, label, position, interval
    ):  # https://python-course.eu/tkinter/sliders-in-tkinter.php
        """
        Add a slider with a specific lable at the desired position

        :param label: the label of the slider
        :type label: str
        :param position: (x,y) position in the window
        :type position: array
        :param interval: min and max value of the slider
        :type interval: array
        """
        pass

    def projection(self, vector):
        """
        Projects point in 3D onto the xy-plane in 2d for rendering

        :param vector: a three dimensional vector
        :type vector: array
        """
        pass

    def getcoord(
        self, event
    ):  # https://stackoverflow.com/questions/69533396/python-tkinter-get-mouse-coordinates-as-global-variables-on-click-on-canvas
        """
        This method gets the coordinate of the mouse on a triggered event. We can set the event to mouse click 1 when initializing the object.
        When the event is triggered we also need to update the calculated brightness.

        :param event:
        :type event: event
        """
        pass

    def display_widget(self, coords):
        """
        Plots the set of coordinates on the canvas

        :param coords: every coordinate of the widget
        :type coords: ndarray
        """
        pass

    def save_fig(self, filename):
        """
        save the picture to a file with specified filename

        :param filename: name of the save picture
        :type filename: str
        """


def main1():
    start_time = time.time()
    sphere = Sphere(500)
    coords = sphere.coords
    print("--- %s seconds ---" % (time.time() - start_time))
    window = Tk()
    canvas = Canvas(
        window, width=2 * sphere.radius, height=2 * sphere.radius, background="#000000"
    )
    canvas.pack()
    img = PhotoImage(width=WIDTH, height=HEIGHT)
    canvas.create_image((WIDTH / 2, HEIGHT / 2), image=img, state="normal")
    C = np.array([255, 64, 128])
    for coord in coords:
        img.put(
            rgb_to_hex(coord[3] * C),
            (coord[0] + sphere.radius, coord[1] + sphere.radius),
        )
    print("--- %s seconds ---" % (time.time() - start_time))
    mainloop()


def main2():
    session = Session(10)
    print(session.sphere.coords)


if __name__ == "__main__":
    main1()
