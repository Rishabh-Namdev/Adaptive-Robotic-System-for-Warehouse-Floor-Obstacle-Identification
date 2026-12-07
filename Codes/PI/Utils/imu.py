"""Read the yaw angle (degrees) streamed by the IMU Arduino over serial.

Note: Utils/motion.py opens the same serial port, so use one or the other in a script.
"""
import serial

ser = serial.Serial('/dev/ttyUSB0', 9600)


def getYaw():
    count = 0
    while True:
        if(ser.in_waiting > 0):
            count += 1
            line = ser.readline()
            # Avoid first n-lines of serial info
            if count > 10:
                # Strip serial stream of characters
                line = line.rstrip().lstrip()
                line = str(line)
                line = line.strip("'")
                line = line.strip("b'")
                line = float(line)
                #print(count, line,"\n")
                return line
