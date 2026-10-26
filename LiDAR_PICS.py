# /!\ /!\ /!\  /!\  /!\  /!\  /!\  /!\  /!\  /!\  /!\  /!\  /!\
# The classification scheme is defined in scanners/generic.py/getTargetIndices.
# The relevant information must also be defined in scanners/lidar.py/performScan.
# /!\ /!\ /!\  /!\  /!\  /!\  /!\  /!\  /!\  /!\  /!\  /!\

import bpy
import numpy as np
import bmesh
import math
import json
import os, time
import random
import range_scanner
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import sys
argv = sys.argv
id_scene = argv[argv.index('id_scene')+1]

bpy.ops.preferences.addon_enable(module='range_scanner')

def overlap(object1, object2):
    # Based on https://blender.stackexchange.com/questions/71289/using-overlap-to-check-if-two-meshes-are-intersecting
    # Compute mesh for the two objects
    bmesh1 = bmesh.new()
    bmesh1.from_mesh(object1.data)
    bmesh2 = bmesh.new()
    bmesh2.from_mesh(object2.data)

    # Project meshes intro world coordinates
    bmesh1.transform(object1.matrix_world)
    bmesh2.transform(object2.matrix_world)
    
    # Compute BVH trees for each mesh
    bvh1 = BVHTree.FromBMesh(bmesh1)
    bvh2 = BVHTree.FromBMesh(bmesh2)
    
    # Check if the two meshes overlap
    return bvh1.overlap(bvh2)


def object_center(object):
    return 0.125 * sum((Vector(b) for b in object.bound_box), Vector()) 

# Function to get median points of a door
def get_median_position(obj) :
    '''
        Entry :
            obj : an blender object (not a name, string ... it's a bpy object)
        Return :
            median_position : the position of door, to place the scanner
    '''

    mesh = obj.data
    mesh.calc_loop_triangles()  # Ensure triangulated data for processing
    # Sum all the vertex coordinates in world space
    total_position = Vector((0, 0, 0))
    for vertex in mesh.vertices:
        world_position = obj.matrix_world @ vertex.co
        total_position += world_position
    # Calculate the median by dividing by the number of vertices
    median_position = total_position / len(mesh.vertices)
    # print(f"Median position of '{obj}' is: {median_position}")
    return median_position


##################################
# Var
dic_saving = dict()
# Parameter for RTC360 resolution
# Low 12mm at 10m // Medium 6mm at 10m // High 3mm at 10m
# Range max (130m) // range min (0.5m) 
res_leica = 12*10**-3 # Low resolution
    # Mayebe double in code -> so medium resolution
resolutionx = math.atan(res_leica/10) * (180/math.pi)
resolutiony = math.atan(res_leica/10) * (180/math.pi)

data_path = "INFINIGEN/other_remote_server/"
saving_path = 'INFINIGEN/pointclouds/'

# id_scene type of '17c45.blend'
blend_list = [e for e in os.listdir(data_path) if '.blend' in e and str(id_scene) in e]

##################################


for blend_file in blend_list :

    ##################################
    #### Infinigen
    bpy.ops.wm.open_mainfile(filepath=data_path + blend_file)

    scn = bpy.context.scene
   
    # Delete cube
    try :
        objs = [bpy.context.scene.objects['Camera'], bpy.context.scene.objects['Cube']]
        with bpy.context.temp_override(selected_objects=objs):
            bpy.ops.object.delete()
    except : print('no camera')

# =======>
    # ****** First : we need to random opened door
    for door in bpy.data.collections["unique_assets:doors"].all_objects:
        door.rotation_euler[2] = -0.8 * (random.random()) * math.pi
    # Update the scene
        # (this is needed because the matrix_world attribute of the doors has changed)
    bpy.context.view_layer.update()
    for door in bpy.data.collections["unique_assets:doors"].all_objects:
        door_radius = door.dimensions[0]
        door_center = 0.125 * sum((Vector(b) for b in door.bound_box), Vector())

        for object in (o for o in bpy.data.collections['unique_assets'].objects if "spawn_asset" in o.name): # iterate over all objects
            object_radius = max(object.dimensions[:2])
            
            # Check if object is close to door    
            obj_to_door = (object.matrix_world @ object_center(object) - door.matrix_world @ object_center(door))[:2]
            distance = math.sqrt(obj_to_door[0]**2 + obj_to_door[1] ** 2)
            allowed_radius = 0.5 * door_radius + 0.5 * object_radius
            if distance < allowed_radius:
                print(f"Checking collision with {object.name} that is too close")    
                print(f"distance={distance}, total radius={allowed_radius}")
                # If overlap, set the door at a maximum 90° opening
                # We assume that all doors can open fully at 90°, this might be wrong if Infinigen generates weird layouts
                if overlap(door, object):
                    door.rotation_euler[2] = - 0.5 * math.pi
                    print(f"Door {door.name} is in collision with {object.name}, setting opening to max 90°")
                    continue
# =======<
    # To secure whole process (ie image generation and other...) scanner position and door rotation are saved in json
        if door.name not in dic_saving : 
            dic_saving[door.name] = [door.rotation_euler[0], 
                                      door.rotation_euler[1], 
                                      door.rotation_euler[2]]

# =======>
    # ****** Second : we set scanner position with camera creation
    for exterior in bpy.data.collections["unique_assets:room_exterior"].all_objects :
        coordinates = exterior.location
        # Store coordinates
        print(f"Coordonnées de {exterior.name}: X={coordinates.x}, Y={coordinates.y}, Z={coordinates.z}")

        # Adding corresponding camera
        print('-------> ', exterior.name)
        cle = exterior.name
        cam = bpy.data.cameras.new("Camera_coord_" + str(cle))
        cam.lens = 18
        cam_obj = bpy.data.objects.new("Camera_coord_" + str(cle), cam)
        if coordinates.z < 1 : 
            cam_obj.location = ( coordinates.x, coordinates.y, coordinates.z + 1 )
        else :
            cam_obj.location = ( coordinates.x, coordinates.y, coordinates.z )
        cam_obj.rotation_euler = (1.57,0,-1.57)
        # camera for blender : 90/0/-90

        scn.collection.objects.link(cam_obj)

        print('Generate point clouds !! ')

        # Generate point clouds !
        t1 = time.time()
        range_scanner.ui.user_interface.scan_rotating(
            bpy.context, 
            scannerObject=bpy.context.scene.objects["Camera_coord_" + str(cle)],
            xStepDegree=resolutionx, fovX=359.9, yStepDegree=resolutiony, fovY=120, rotationsPerSecond=1,
            reflectivityLower=0.0, distanceLower=0.5, reflectivityUpper=0.0, distanceUpper=130, maxReflectionDepth=2,
            enableAnimation=False, frameStart=1, frameEnd=1, frameStep=1, frameRate=1,
            addNoise=False, noiseType='gaussian', mu=0.0, sigma=0.01, noiseAbsoluteOffset=0.0, noiseRelativeOffset=0.0, 
            simulateRain=False, rainfallRate=0.0, 
            addMesh=True,
            exportLAS=True, exportHDF=False, exportCSV=False, exportPLY=False, exportSingleFrames=False,
            dataFilePath=saving_path, dataFileName=blend_file[:-6] + '_' + str(cle),
            debugLines=False, debugOutput=False, outputProgress=True, measureTime=False, singleRay=False, destinationObject=None, targetObject=None
        )
        print('Processing time ... ', time.time() - t1)
# =======<

    # To secure whole process (ie image generation and other...) scanner position and door rotation are saved in json
        dic_saving['Scanner_pos_' + exterior.name] = cam_obj.location

    
    # ****** Third : we need to generate indoor point clouds below the door
        # but before we need to randomly open the door with an angle between [-90°, -140°]
    for door in bpy.data.collections["unique_assets:doors"].all_objects:

        print('------------------- ', door.name, ' --------------- ')

        door.rotation_euler[2] = - random.randint(90, 140) * (math.pi / 180)
        coordinates = door.location
        pos = get_median_position(door)
        cle = door.name
        cam = bpy.data.cameras.new("Camera_coord_" + str(cle))
        cam.lens = 18
        cam_obj = bpy.data.objects.new("Camera_coord_" + str(cle), cam)
        if coordinates.z < 1 : 
            cam_obj.location = ( pos[0], pos[1], pos[2] + 1 )
        else :
            cam_obj.location = ( pos[0], pos[1], pos[2])
        cam_obj.rotation_euler = (1.57,0,-1.57)
        # camera for blender : 90/0/-90

        scn.collection.objects.link(cam_obj)

        # =======
        # Not mandatory to for loop all door !! 
        door_radius = door.dimensions[0]
        door_center = 0.125 * sum((Vector(b) for b in door.bound_box), Vector())

        for object in (o for o in bpy.data.collections['unique_assets'].objects if "spawn_asset" in o.name): # iterate over all objects
            object_radius = max(object.dimensions[:2])
                
            # Check if object is close to door    
            obj_to_door = (object.matrix_world @ object_center(object) - door.matrix_world @ object_center(door))[:2]
            distance = math.sqrt(obj_to_door[0]**2 + obj_to_door[1] ** 2)
            allowed_radius = 0.5 * door_radius + 0.5 * object_radius
            if distance < allowed_radius:
                print(f"Checking collision with {object.name} that is too close")    
                print(f"distance={distance}, total radius={allowed_radius}")
                # If overlap, set the door at a maximum 90° opening
                # We assume that all doors can open fully at 90°, this might be wrong if Infinigen generates weird layouts
                if overlap(door, object):
                    door.rotation_euler[2] = - 0.5 * math.pi
                    print(f"Door {door.name} is in collision with {object.name}, setting opening to max 90°")
                    continue
        # =======
    # To secure whole process (ie image generation and other...) scanner position and door rotation are saved in json
        if door.name + 'v2' not in dic_saving :
            dic_saving[door.name + 'v2'] = [door.rotation_euler[0], 
                                            door.rotation_euler[1], 
                                            door.rotation_euler[2]]
            dic_saving['Scanner_pos_' + door.name] = [door.rotation_euler[0], 
                                            door.rotation_euler[1], 
                                            door.rotation_euler[2]]

        # Generate point clouds !
        t1 = time.time()
        range_scanner.ui.user_interface.scan_rotating(
            bpy.context, 
            scannerObject=bpy.context.scene.objects["Camera_coord_" + str(cle)],
            xStepDegree=resolutionx, fovX=359.9, yStepDegree=resolutiony, fovY=120, rotationsPerSecond=1,
            reflectivityLower=0.0, distanceLower=0.5, reflectivityUpper=0.0, distanceUpper=130, maxReflectionDepth=2,
            enableAnimation=False, frameStart=1, frameEnd=1, frameStep=1, frameRate=1,
            addNoise=False, noiseType='gaussian', mu=0.0, sigma=0.01, noiseAbsoluteOffset=0.0, noiseRelativeOffset=0.0, 
            simulateRain=False, rainfallRate=0.0, 
            addMesh=True,
            exportLAS=True, exportHDF=False, exportCSV=False, exportPLY=False, exportSingleFrames=False,
            dataFilePath=saving_path, dataFileName=blend_file[:-6] + '_' + str(cle),
            debugLines=False, debugOutput=False, outputProgress=True, measureTime=False, singleRay=False, destinationObject=None, targetObject=None
        )
        print('Processing time ... ', time.time() - t1)

        door.rotation_euler[2] = - random.randint(0, 140) * (math.pi / 180)
    # To secure whole process (ie image generation and other...) scanner position and door rotation are saved in json
        if door.name + 'v3'  not in dic_saving :
            dic_saving[door.name + 'v3'] = [door.rotation_euler[0], 
                                            door.rotation_euler[1], 
                                            door.rotation_euler[2]]
            
    names = []
    save_vect = np.zeros((len(dic_saving), 3), dtype=np.float64) ; i = 0
    for element in dic_saving :
        names.append(element)
        save_vect[i, 0] = dic_saving[element][0]
        save_vect[i, 1] = dic_saving[element][1]
        save_vect[i, 2] = dic_saving[element][2]
        i+=1
    DAT =  np.column_stack((np.array(names), save_vect))
    print(blend_file[:-6])
    np.savetxt(saving_path + 'Door_' + blend_file[:-6], DAT, delimiter=";", fmt="%s") 
