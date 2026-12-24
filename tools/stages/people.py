"""One spectator with raised arms, for the 3D front rows and for the picture of the rows behind."""
import math

from kit import Part
from mathutils import Vector


def person(name, looks, sides=8, wide=1.0, hair="short", arms=None):
    """`looks` are the materials for skin, cloth, legs and hair, and for skin and cloth
    of the arms. `arms` holds elbow and hand of the left (x < 0) and right arm. Faces -y."""
    skin, cloth, legs, dark, arm_skin, arm_cloth = looks
    part = Part(name)

    def ring(z, rx, ry, y=0.0):
        return [Vector((rx * math.cos(math.tau * i / sides), y + ry * math.sin(math.tau * i / sides), z)) for i in range(sides)]
    for side in (-1, 1):
        part.tube([(side * 0.12, 0.0, 0.0), (side * 0.11, -0.01, 0.45), (side * 0.09, 0.0, 0.88)], [0.065, 0.08, 0.1], legs, 5)
    part.sweep([ring(0.84, 0.165 * wide, 0.115), ring(1.05, 0.15 * wide, 0.105), ring(1.28, 0.2 * wide, 0.125, -0.01),
                ring(1.41, 0.2 * wide, 0.1), ring(1.47, 0.08, 0.07)], cloth, caps="s")
    part.lathe([(0.055, 1.44), (0.055, 1.53)], skin, 6)
    part.lathe([(0.03, 1.5), (0.085, 1.535), (0.1, 1.62), (0.09, 1.7), (0.0, 1.74)], skin, sides, squash=1.12)
    shapes = {
        "short": [(0.103, 1.655), (0.108, 1.7), (0.075, 1.755), (0.0, 1.775)],
        "long": [(0.13, 1.44), (0.125, 1.6), (0.112, 1.7), (0.075, 1.76), (0.0, 1.78)],
        "cap": [(0.115, 1.665), (0.112, 1.72), (0.08, 1.765), (0.0, 1.78)],
        "bald": []}[hair]
    if shapes:
        part.lathe(shapes, cloth if hair == "cap" else dark, sides, (0, 0.075 if hair == "long" else 0.022, 0), squash=1.12)
    if hair == "cap":
        part.box((0, -0.15, 1.675), (0.15, 0.12, 0.015), cloth)
    for side, (elbow, hand) in zip((-1, 1), arms or (((-0.4, -0.05, 1.55), (-0.3, -0.12, 1.86)), ((0.4, -0.05, 1.55), (0.3, -0.12, 1.86)))):
        shoulder = Vector((side * 0.185 * wide, 0, 1.385))
        part.tube([shoulder, elbow], [0.062, 0.048], arm_cloth, 5)
        fist = Vector(hand)
        way = (fist - Vector(elbow)).normalized()
        part.tube([elbow, fist, fist + way * 0.03, fist + way * 0.11], [0.044, 0.03, 0.05, 0.035], arm_skin, 5, "e")
    return part
