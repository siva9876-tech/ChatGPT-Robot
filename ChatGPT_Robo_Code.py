import openai
import speech_recognition as sr
import pyttsx3
import RPi.GPIO as GPIO
import time
GPIO.setmode(GPIO.BCM)
import tkinter as tk
import threading
import sys

# ================= API =================
openai.api_key = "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"

# ================= GPIO =================
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

tr=21
ec=20

GPIO.setup(ec,GPIO.IN)
GPIO.setup(tr,GPIO.OUT)

maxTime=0.04

m11=26
m12=19
m21=13
m22=6

GPIO.setup(m11,GPIO.OUT)
GPIO.setup(m12,GPIO.OUT)
GPIO.setup(m21,GPIO.OUT)
GPIO.setup(m22,GPIO.OUT)

# ================= ENGINE =================
engine=pyttsx3.init()

# ================= GUI =================
root = tk.Tk()
root.title("AI Robot")
root.attributes('-fullscreen',True)

canvas = tk.Canvas(root,width=400,height=300,bg="white")
canvas.pack()

status_label = tk.Label(root,text="How can I help you ?",font=("Arial",28))
status_label.pack()

# Subtitle text (spoken text display)
speech_text = tk.Label(root,text="",font=("Arial",22),wraplength=900,fg="blue")
speech_text.pack(pady=20)

# Robot Face
left_eye = canvas.create_oval(120,80,160,120,fill="black")
right_eye = canvas.create_oval(240,80,280,120,fill="black")
mouth = canvas.create_line(150,200,250,200,width=5)

# ================= FACE STATES =================
def set_listening():

    canvas.coords(mouth,150,200,250,200)
    status_label.config(text="Listening...")
    root.update()

def set_speaking():

    canvas.coords(mouth,150,180,250,220)
    status_label.config(text="Speaking...")
    root.update()

def set_idle():

    canvas.coords(mouth,150,200,250,200)
    status_label.config(text="How can I help you ?")
    root.update()

# ================= STOP =================
def stop_program():

    GPIO.cleanup()
    root.destroy()
    sys.exit()

# STOP button
stop_btn=tk.Button(root,text="STOP ROBOT",font=("Arial",20),bg="red",fg="white",command=stop_program)
stop_btn.pack(pady=20)

# ESC key exit
def exit_program(event):
    stop_program()

root.bind("<Escape>", exit_program)

# ================= ULTRASONIC =================
def ultra():

    GPIO.output(tr,True)
    time.sleep(0.00001)
    GPIO.output(tr,False)

    pulse_start=time.time()
    timeout=pulse_start+maxTime

    while GPIO.input(ec)==0 and pulse_start<timeout:
        pulse_start=time.time()

    pulse_end=time.time()
    timeout=pulse_end+maxTime

    while GPIO.input(ec)==1 and pulse_end<timeout:
        pulse_end=time.time()

    pulse_duration=pulse_end-pulse_start
    distance=pulse_duration*17150
    return round(distance,2)

# ================= MOTOR =================
def forward():

    GPIO.output(m11,1)
    GPIO.output(m12,0)
    GPIO.output(m21,1)
    GPIO.output(m22,0)

def backward():

    GPIO.output(m11,0)
    GPIO.output(m12,1)
    GPIO.output(m21,0)
    GPIO.output(m22,1)

def left():

    GPIO.output(m11,0)
    GPIO.output(m12,1)
    GPIO.output(m21,1)
    GPIO.output(m22,0)

def right():

    GPIO.output(m11,1)
    GPIO.output(m12,0)
    GPIO.output(m21,0)
    GPIO.output(m22,1)

def stop():

    GPIO.output(m11,0)
    GPIO.output(m12,0)
    GPIO.output(m21,0)
    GPIO.output(m22,0)

# ================= SPEAK =================
def speak(text):

    speech_text.config(text=text)

    set_speaking()

    engine.say(text)
    engine.runAndWait()

    set_idle()

# ================= VOICE LOOP =================
def voice_loop():

    r=sr.Recognizer()

    speak("Hello. How can I help you")

    while True:

        dist=ultra()
        print("Distance:",dist)

        with sr.Microphone() as source:

            set_listening()
            audio=r.listen(source)

        try:

            text=r.recognize_google(audio).lower()
            print("You:",text)

            if "forward" in text:

                speak("Moving forward")
                forward()

            elif "backward" in text:

                speak("Moving backward")
                backward()

            elif "left" in text:

                speak("Turning left")
                left()

            elif "right" in text:

                speak("Turning right")
                right()

            elif "stop" in text:

                speak("Stopping")
                stop()

            elif "shutdown" in text:

                speak("Shutting down robot")
                stop_program()

            else:

                prompt="Answer in only two short sentences: "+text

                response=openai.Completion.create(
                    engine="gpt-3.5-turbo-instruct",
                    prompt=prompt,
                    temperature=0.2,
                    max_tokens=40
                )

                reply=response['choices'][0]['text'].strip()

                speak(reply)

        except:
            pass

# ================= THREAD =================
threading.Thread(target=voice_loop,daemon=True).start()

root.mainloop()
