import requests
import json
import time
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import pandas as pd
import csv

ARDUINO_IP = ""
URL = ""

data = pd.DataFrame(columns=['Time', 'Flow', 'Level'])
GLOBAL_DATA_LIMIT = 60 

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))
 
ax1.set_title("Flow Rate") 
ax1.set_xlabel("Time")
ax1.set_ylabel("Flow Rate (LPM)")
line1, = ax1.plot([], [], label="Flow Rate (LPM)") 
ax1.legend()

ax2.set_title("Liquid Level")
ax2.set_xlabel("Time")
ax2.set_ylabel("Level (CM)")
line2, = ax2.plot([], [], label="Level (CM)", color='orange')
ax2.legend()


def animate(i): 
    global data, line1, line2, ax1, ax2
    try:
        response = requests.get(URL, timeout=0.5) 

        if response.status_code == 200:
            new_data = response.json()
            new_row = pd.DataFrame({
                'Time': [datetime.now()], 
                'Flow': [new_data.get('flow_LPM')],
                'Level': [new_data.get('level_cm')]
            })
            
            data = pd.concat([data, new_row], ignore_index=True)
            data = data.iloc[-GLOBAL_DATA_LIMIT:]
        else:
            print("Error")

    except requests.exceptions.RequestException as e:
        print(f"Connection Error: {e}")
        return

    except json.JSONDecodeError:
        print("Parsing Error")
        return
    
    line1.set_data(data['Time'], data['Flow'])
    line2.set_data(data['Time'], data['Level'])

    ax1.relim()
    ax1.autoscale_view()
    ax2.relim()
    ax2.autoscale_view()
    
    fig.autofmt_xdate()

ani = FuncAnimation(fig, animate, interval=200)

print(f"Starting live visualization. Polling {URL} every 200ms...")
plt.show()