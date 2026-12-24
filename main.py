# Importing libraries
from picamzero import Camera
from time import sleep, time
from datetime import datetime
from exif import Image
import cv2
import math
import os # check

start_time = time() # starting time
# Constant variables
GSD = 12648
Ideal_time_running = 480   # 8 minutes running time in seconds
Feature_number = 1000 # nr of features it measures
delay_in_loop = 2         # seconds between loops
nr_loops2save_image = 6         # keep 1 photo every 6 loops

# Seting up camera
camera = Camera()
camera.resolution = (4056, 3040)

# Time and image functions
def capture_image(i):
    filename = f"image_{i:03d}.jpg"
    camera.take_photo(filename)
    return filename

def get_time(image):
    with open(image, 'rb') as f:
        img = Image(f)
        return datetime.strptime(img.get("datetime_original"), '%Y:%m:%d %H:%M:%S')

def get_time_difference(image_1, image_2):
    return (get_time(image_2) - get_time(image_1)).seconds


# Image processing Open CV funvtions

def convert_to_cv(image_1, image_2):
    return cv2.imread(image_1, 0), cv2.imread(image_2, 0)

def calculate_features(image_1_cv, image_2_cv, Feature_number):
    orb = cv2.ORB_create(nfeatures=Feature_number)
    key_p1, des_1 = orb.detectAndCompute(image_1_cv, None)
    key_p2, des_2 = orb.detectAndCompute(image_2_cv, None)
    return key_p1, key_p2, des_1, des_2

def calculate_matches(des_1, des_2):
    F_brute = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = F_brute.match(des_1, des_2)
    return sorted(matches, key=lambda x: x.distance)

def find_matching_coordinates(key_p1, key_p2, matches):
    coord1 = []
    coord2 = []
    for m in matches:
        coord1.append(key_p1[m.queryIdx].pt)
        coord2.append(key_p2[m.trainIdx].pt)
    return coord1, coord2

def calc_lengte_avr(coord1, coord2): #calculating the average feature distance
    if not coord1:
        return 0
    return sum(math.hypot(c1[0]-c2[0], c1[1]-c2[1]) for c1, c2 in zip(coord1, coord2)) / len(coord1)

def calculate_speed(feature_distance, GSD, deltat):
    if deltat == 0:
        return 0
    distance_km = feature_distance * GSD / 100000
    return distance_km / deltat


# Initial program/pre-loop conditions
cumulative_speed = 0
nr_trials = 0
i = 1  # photo counter

total_time_taken = 0

# Capture initial image
previous_image = capture_image(i)
print(f"Initial image captured: {previous_image}")
i += 1

# Main loop/taking measurements & processing data
while total_time_taken <= Ideal_time_running:
    current_image = capture_image(i)
    
    # Calculation of velocity every loop
    deltat = get_time_difference(previous_image, current_image)
    image_1_cv, image_2_cv = convert_to_cv(previous_image, current_image)
    key_p1, key_p2, des_1, des_2 = calculate_features(image_1_cv, image_2_cv, Feature_number)
    matches = calculate_matches(des_1, des_2)
    coord1, coord2 = find_matching_coordinates(key_p1, key_p2, matches)
    mean_distance = calc_lengte_avr(coord1, coord2)
    speed = calculate_speed(mean_distance, GSD, deltat)
    # recording speed cumulatively
    cumulative_speed += speed
    nr_trials += 1
    
    # deleting 5/6 photos taken to meet regulations
    if (i-1) % nr_loops2save_image != 0:
        if os.path.exists(previous_image):
            os.remove(previous_image)
    
    # Keeping every 6th photo to ensure photo limit isnt exceeded
    if i % nr_loops2save_image == 0:
        print(f"Saved photo: {current_image}")
    
    # Update previous image for next loop
    previous_image = current_image
    i += 1
    total_time_taken = time() - start_time
    sleep(delay_in_loop)

# Finding final result to 3 dp
average_speed = cumulative_speed / nr_trials if nr_trials > 0 else 0 #to avoid crash
with open("result.txt", "w") as f:
    f.write(f"{average_speed:.3f}")
    
#there was an alternative program that we would have liked to upload, because the mathematics behind is very interesting and higly deductive as a means to derive the velocity.
#However, unfortunately we couldn't confirm whether the library astro_pi_orbit was allowed to obtain coordinates [becuase of possible published data concerns] despite sending emails for confirmation.
#We wanted to make sure that even if this alternative isnt used it can be a part of the submission, so we leave it as a comment below.
#The estimations reach as close as 7.62kmps because it does what GSD can never do on its own: correctly factor earth's rotation regardless of orientation and not depend on fatures being stationary
#While we understand it may not be uploaded we urge for you to take a look to see if this method is valuable by any measure.
#Thank you for taking the time to read this, the program below:

#Importing necessary libraries
#from datetime import datetime, timedelta
#from picamzero import Camera
#from time import sleep, time
#import numpy as np
#from sense_hat import SenseHat
#from astro_pi_orbit import ISS
# Starting the time
#start_time=time()
# Changing notation for functions, for ease
#iss = ISS()
#  Setting up camera
#camera = Camera()
# Setting specific variables to zero such as the number of trials or the total time taken
#i=0
#nr_trials=0
#cumulative_velocity=0
#total_time_taken=0
# Defining the distance between the ISS and centre of earth
#Centre_of_earth2ISS= 6773.3447714
# Taking initial picture of ISS when i=0
#camera.take_photo(f'image_{i:03d}.jpg')
# Starting the while loop that measures the cumulative velocity using longitude and latitude measurements over time (this loop does not run for longer then 480 seconds, 8 minutes)
#while (total_time_taken<480.0):
    # Calculates the angles of latitude and longitude in radian using the iss coordinates function to make measurements
#    point=iss.coordinates()
#    latitude_deg=point.latitude.degrees
#    longitude_deg=point.longitude.degrees
#    t1=time() # initial time, used to measure the exact time difference between measurements of latitude and longitude
#    lat_rad= np.deg2rad(latitude_deg)
#    long_rad= np.deg2rad(longitude_deg)
#    # Finding the xyz coordinates of a three dimensional space using the identities mentioned in the document
#    x=np.sin(long_rad)*np.cos(lat_rad)
#    y=np.sin(lat_rad)
#    z=np.cos(lat_rad)*np.cos(long_rad)
    # Sets a 12 second time delay for the ISS to travel before latitude and longitude measurements will be made again, allows for 40 trials to be made
#    sleep(12)
    # The second set of xyz coordinates, x1, y1, z1 are found using the same method and identities previously using latitude and longitude
#    point= iss.coordinates()
#    latitude_deg=point.latitude.degrees
#    longitude_deg=point.longitude.degrees
#    t2=time() # Final time, used to measure the exact time difference between measurements of latitude and longitude
#    lat_rad= np.deg2rad(latitude_deg)
#    long_rad= np.deg2rad(longitude_deg)
#    # Calculation of exact change in time (dt) using initial and final time in each loop
#    deltat=t2-t1 
#    x1=np.sin(long_rad+np.pi*deltat/(12*3600))*np.cos(lat_rad) #adding phase caused by earth's rotation
#    y1=np.sin(lat_rad)
#    z1=np.cos(lat_rad)*np.cos(long_rad+np.pi*deltat/(12*3600))#adding phase caused by earth's rotation
    
    # Calculation of each velocity trial of the ISS using the product of the distance between the centre of earth with the ISS and arc cosine of the dot product of the two vectors (x,y,z) and (x1,y1,z1) divided by delta time
#    v=(Centre_of_earth2ISS*(np.arccos(x*x1+y*y1+z*z1)))/deltat
    # changing i to take more pictures
#    if nr_trials % 2 == 0:
#        i += 1
#        camera.take_photo(f'image_{i:03d}.jpg')# Takes one picture every two loops
#    print(np.arccos(x*x1+y*y1+z*z1)) # Printing the angular displacement (arc cosine of the vector's dot product)
#    cumulative_velocity=cumulative_velocity+v # Adding the velocity to the cumulative velocity in each loop to measure of the sum of all the velocity trials
#    nr_trials=nr_trials+1 # Adding 1 to each loop for the exact number of total trials, in case the program buffer's at some point and the total number of trials taken is less than the 40 expected
    # measuring the absolute average velocity rounded to 3dp, 4sf
#    Avr_velocity=abs(cumulative_velocity/nr_trials)
#    final_velocity=round(Avr_velocity, 3)
#    end_time=time()
#    total_time_taken= end_time-start_time # finding the total amount of time taken since the program ran
#    if total_time_taken>550: #ensuring the program kills itself if too much time is taken
#        with open("result.txt", "w") as f:
#            f.write("{:.5g}".format(final_velocity))# guarantees that the program saves the velocity in a file and breaks before 550 seconds
#        break
# creating a file with the final velocity
#with open("result.txt", "w") as f:
 
# f.write("{:.5g}".format(final_velocity))
