class Point:
    x: float
    z: float

    offset: float

    def __init__(self, _x:float, _z:float, _offset:float):
        self.x = _x
        self.z = _z
        self.offset = _offset