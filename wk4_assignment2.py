'''
EXIF Data Acquistion Example
'''

'''
Using this script provide as a baseline.
Expand the script as follows:

1) Allow the user to enter a path to a directory containing jpeg files.
2) Using that path, process all the .jpg files contained in that folder  (use theimages set of images)
3) Extract the GPS Coordinates for each jpg (if they exist) and then map the coordinates

NOTE: There are several ways to do this, however, the easiest method would be to use the MapMaker App, at https;//mapmakerapp.com/
      you can either manually enter the lat/lon values your script generates or you can place your results in a CSV file and upload
      the data to the map.

'''


# Ana Juenger September 20, 2025
#Assignment 6: EXIF Data Aquisition 


# Usage Example:
# python Assignment 6
#
# Requirement: Python 3.x
#
# Requirement: 3rd Party Library that is utilized is: PILLOW
#                   pip install PILLOW  from the command line
#                   this is already installed in the Virtual Desktop


''' LIBRARY IMPORT SECTION '''

import os                       # Python Standard Library : Operating System Methods
import sys                      # Python Standard Library : System Methods
from datetime import datetime   # Python Standard Libary datetime method from Standard Library

# import the Python Image Library 
# along with TAGS and GPS related TAGS
# Note you must install the PILLOW Module
# pip install PILLOW

from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


# import the prettytable library
from prettytable import PrettyTable

def ExtractGPSDictionary(fileName):
    ''' Function to Extract GPS Dictionary '''
    try:
        pilImage = Image.open(fileName)
        exifData = pilImage._getexif()

    except Exception:
        # If exception occurs from PIL processing
        # Report the 
        return None, None

    # Interate through the exifData
    # Searching for GPS Tags

    imageTimeStamp = "NA"
    cameraModel = "NA"
    cameraMake = "NA"
    gpsData = False

    gpsDictionary = {}

    if exifData:

        for tag, theValue in exifData.items():

            # obtain the tag
            tagValue = TAGS.get(tag, tag)
            print(tagValue)
            # Collect basic image data if available

            if tagValue == 'DateTimeOriginal':
                imageTimeStamp = exifData.get(tag).strip()

            if tagValue == "Make":
                cameraMake = exifData.get(tag).strip()

            if tagValue == 'Model':
                cameraModel = exifData.get(tag).strip()

            # check the tag for GPS
            if tagValue == "GPSInfo":

                gpsData = True;

                # Found it !
                # Now create a Dictionary to hold the GPS Data

                # Loop through the GPS Information
                for curTag in theValue:
                    gpsTag = GPSTAGS.get(curTag, curTag)
                    gpsDictionary[gpsTag] = theValue[curTag]

        basicExifData = [imageTimeStamp, cameraMake, cameraModel]    

        return gpsDictionary, basicExifData

    else:
        return None, None

# End ExtractGPSDictionary ============================


def ExtractLatLon(gps):
    ''' Function to Extract Lattitude and Longitude Values '''

    # to perform the calcuation we need at least
    # lat, lon, latRef and lonRef
    
    try:
        latitude     = gps["GPSLatitude"]
        latitudeRef  = gps["GPSLatitudeRef"]
        longitude    = gps["GPSLongitude"]
        longitudeRef = gps["GPSLongitudeRef"]

        lat, lon = ConvertToDegreesV1(latitude, latitudeRef, longitude, longitudeRef)

        gpsCoor = {"Lat": lat, "LatRef":latitudeRef, "Lon": lon, "LonRef": longitudeRef}

        return gpsCoor

    except Exception as err:
        return None

# End Extract Lat Lon ==============================================


def ConvertToDegreesV1(lat, latRef, lon, lonRef):
    
    degrees = lat[0]
    minutes = lat[1]
    seconds = lat[2]
    try:
        seconds = float(seconds)
    except:
        seconds = 0.0

    latDecimal = float ( (degrees +(minutes/60) + (seconds)/(60*60) ) )
        
    if latRef == 'S':
        latDecimal = latDecimal*-1.0
        
    degrees = lon[0]
    minutes = lon[1]
    seconds = lon[2]
    try:
        seconds = float(seconds)
    except:
        seconds = 0.0
    
    lonDecimal = float ( (degrees +(minutes/60) + (seconds)/(60*60) ) )
    
    if lonRef == 'W':
        lonDecimal = lonDecimal*-1.0
    
    return(latDecimal, lonDecimal)


''' MAIN PROGRAM ENTRY SECTION '''

if __name__ == "__main__":
    '''
    pyExif Main Entry Point
    '''
    print("\nExtract EXIF Data from JPEG Files")

    print("Script Started", str(datetime.now()))
    print()

    ''' PROCESS EACH JPEG FILE SECTION '''

    latLonList = []
    targetFile = "../images/barn.jpg"  #or wherever you have the image 
    if os.path.isfile(targetFile):
        gpsDictionary, exifList = ExtractGPSDictionary(targetFile)
            
        if exifList:
            TS = exifList[0]
            MAKE = exifList[1]
            MODEL = exifList[2]
        else:
            TS = 'NA'
            MAKE = 'NA'
            MODEL = 'NA'

        print("Photo Details")
        print("-------------")
        print("TimeStamp:    ", TS)
        print("Camera Make:  ", MAKE)
        print("Camera Model: ", MODEL)
        
        if (gpsDictionary != None):

            # Obtain the Lat Lon values from the gpsDictionary
            # Converted to degrees
            # The return value is a dictionary key value pairs

            dCoor = ExtractLatLon(gpsDictionary)

            print("\nGeo-Location Data")
            print("-----------------")

            if dCoor:
                lat = dCoor.get("Lat")
                latRef = dCoor.get("LatRef")
                lon = dCoor.get("Lon")
                lonRef = dCoor.get("LonRef")
                
                if ( lat and lon and latRef and lonRef):
                    print("Lattitude: ", '{:4.4f}'.format(lat))
                    print("Longitude: ", '{:4.4f}'.format(lon))
                else:
                    print("WARNING No GPS EXIF Data")
            else:
                print("WARNING No GPS EXIF Data")                    
        else:
            print("WARNING", " not a valid file", targetFile)

    # Create Result Table Display using PrettyTable
    ''' GENERATE RESULTS TABLE SECTION'''

    ''' Result Table Heading'''
    resultTable = PrettyTable(['File-Name', 'Lat','Lon', 'TimeStamp', 'Make', 'Model'])
    
    
    ''' Your work starts here '''
    
    #asking user for directiry path for where jpeg images are stored  
    dirPath = input(f"Enter directory path: ")
    
    #Looping through each file in user's directory from above
    for fileName in os.listdir(dirPath): 
        
        #checking if the file has a jpeg extension
        if fileName.lower().endswith ((".jpeg", ".jpg")): 
            
            #Creating the path to the file via directory path and file name 
            filePath = os.path.join(dirPath, fileName)
            
            #Grabing the gps and exif data for images
            gpsDictionary , exifList = ExtractGPSDictionary(filePath)
            
            #if the data exist get the time, make and model 
            if exifList is not None: 
                TS = exifList[0]
                MAKE = exifList[1]
                MODEL = exifList[2]
            
            # if exif data doesnt exist or not found mark as n/a  
            else: 
                TS = 'N/A'
                MAKE = 'N/A'
                MODEL = 'N/A'
            
            #if the gps info exists get the latitude and longitude 
            if gpsDictionary is not None: 
                dCoor = ExtractLatLon(gpsDictionary) 
                if dCoor: 
                    # coordinates in the deciamls 
                    lat = dCoor.get("Lat")
                    lon = dCoor.get("Lon")
                # if unable to access them or no info about then output n/a 
                else: 
                    lat = 'N/A'
                    lon = 'N/A'
            # if theres no gps in the directory mark as n/a  
            else: 
                lat = 'N/A'
                lon = 'N/A'
            
            #Putting the row with information below in prettyTable 
            resultTable.add_row([fileName, lat, lon, TS, MAKE, MODEL])
    
    #printing the table with the infomation  
    print(resultTable)
