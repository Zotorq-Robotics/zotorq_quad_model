from Point import Point

import copy
import math

def calcute(calf_points, begin_z_offset, end_z_offset):
    for i in range(len(calf_points) - 1):
        start_point = copy.deepcopy(calf_points[i])
        end_point = copy.deepcopy(calf_points[i + 1])
        
        angle = math.atan((end_point.x - start_point.x) / (end_point.z - start_point.z))

        if i == 0:
            start_point.x += begin_z_offset * math.sin(angle)
            start_point.z += begin_z_offset * math.cos(angle)
        elif i + 2 == len(calf_points):
            end_point.x += end_z_offset * math.sin(angle)
            end_point.z += end_z_offset * math.cos(angle)

        start_point.x += start_point.offset * math.cos(-angle)
        end_point.x += end_point.offset * math.cos(-angle)

        start_point.z += start_point.offset * math.sin(-angle)
        end_point.z += end_point.offset * math.sin(-angle)

        length = math.sqrt(
            (start_point.x - end_point.x) ** 2 + 
            (start_point.z - end_point.z) ** 2)

        print(f"mid_point: ({(start_point.x + end_point.x) * 0.5}, {(start_point.z + end_point.z) * 0.5}), len {length*0.9}, angle {angle}")
