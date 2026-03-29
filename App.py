import numpy as np
from flask import Flask, render_template, flash, request, session, send_file, jsonify
from flask import render_template, redirect, url_for, request
import mysql.connector

app = Flask(__name__)
app.config['DEBUG']
app.config['SECRET_KEY'] = '7d441f27d441f27567d441f2b6176a'


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/AdminLogin")
def AdminLogin():
    return render_template('AdminLogin.html')


@app.route('/NewUser')
def NewUser():
    return render_template('NewUser.html')


@app.route('/UserLogin')
def UserLogin():
    return render_template('UserLogin.html')




@app.route('/Predict')
def Predict():
    return render_template('Predict.html')


@app.route("/adminlogin", methods=['GET', 'POST'])
def adminlogin():
    if request.method == 'POST':
        if request.form['uname'] == 'admin' and request.form['password'] == 'admin':
            conn = mysql.connector.connect(user='root', password='', host='localhost', database='26fibroiddb')
            cur = conn.cursor()
            cur.execute("SELECT * FROM regtb")
            data = cur.fetchall()

            return render_template('AdminHome.html', data=data)
        else:
            flash("UserName or Password Incorrect!")

            return render_template('AdminLogin.html')


@app.route("/AdminHome")
def AdminHome():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='26fibroiddb')
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb")
    data = cur.fetchall()
    return render_template('AdminHome.html', data=data)


@app.route("/newuser", methods=['GET', 'POST'])
def newuser():
    if request.method == 'POST':
        name = request.form['uname']
        mobile = request.form['mobile']
        email = request.form['email']
        address = request.form['address']
        username = request.form['username']
        password = request.form['password']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='26fibroiddb')
        cursor = conn.cursor()
        cursor.execute(
            "insert into regtb values('','" + name + "','" + mobile + "','" + email + "','" + address + "','" + username + "','" + password + "')")
        conn.commit()
        conn.close()
        flash("Record Saved!")
    return render_template('UserLogin.html')


@app.route("/userlogin", methods=['GET', 'POST'])
def userlogin():
    if request.method == 'POST':
        username = request.form['uname']
        password = request.form['password']
        session['uname'] = request.form['uname']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='26fibroiddb')
        cursor = conn.cursor()
        cursor.execute("SELECT * from regtb where username='" + username + "' and password='" + password + "'")
        data = cursor.fetchone()
        if data is None:

            flash("UserName Or Password Incorrect..!")
            return render_template('UserLogin.html', data=data)
        else:
            conn = mysql.connector.connect(user='root', password='', host='localhost', database='26fibroiddb')
            cur = conn.cursor()
            cur.execute("SELECT * FROM regtb where username='" + username + "' and password='" + password + "'")
            data = cur.fetchall()

            flash("you are successfully logged in")
            return render_template('UserHome.html', data=data)


@app.route("/UserHome")
def UserHome():
    uname = session['uname']
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='26fibroiddb')
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb where username='" + uname + "' ")
    data = cur.fetchall()
    return render_template('UserHome.html', data=data)


@app.route("/predict", methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':

        file = request.files['file']
        file.save('static/Out/Test.jpg')
        org = 'static/Out/Test.jpg'

        from ultralytics import YOLO
        import cv2

        # image = cv2.imread(import_file_path)
        image = cv2.imread(org)
        model = YOLO('runs/detect/fibroid/weights/best.pt')

        class_labels = ['fibroid', 'non_fibroid']

        # Perform object detection
        results = model(image, conf=0.2)

        confidences = results[0].boxes.conf  # Confidence scores
        class_indices = results[0].boxes.cls  # Class indices

        if len(confidences) > 0:
            max_confidence_index = confidences.argmax().item()  # Get index of highest confidence
            predicted_class_index = int(class_indices[max_confidence_index].item())  # Get correct class index

            # Ensure index is within bounds
            if 0 <= predicted_class_index < len(class_labels):
                predicted_class = class_labels[predicted_class_index]  # Map index to label
            else:
                predicted_class = "Unknown Class"

            confidence_score = confidences[max_confidence_index].item()  # Get highest confidence score

            print(f"Predicted Class: {predicted_class}")
            print(f"Confidence Score: {confidence_score:.4f}")  # Display with 4 decimal places
        else:
            predicted_class = "No Detections"
            confidence_score = 0.0
            print("No objects detected.")

        if predicted_class == "non_fibroid":
            out = 'Nil'
        elif predicted_class == "fibroid":
            out = 'Uterine fibroid treatments range from symptom management (hormonal pills, IUDs) to procedures that shrink (embolization, radiofrequency ablation, MRgFUS) or remove them (myomectomy, hysterectomy), based on severity and fertility goals. Surgery offers the only complete, long-term cure, though minimally invasive options effectively reduce symptoms and preserve the uterus. '



        else:
            out = 'Please Give Correct Image'

        # Optionally, visualize the results
        annotated_frame = results[0].plot()
        outi = "static/Out/out.jpg"
        cv2.imwrite("static/Out/out.jpg", annotated_frame)

        # Display the annotated frame
        cv2.imshow("YOLO Inference", annotated_frame)
        # cv2.waitKey(0)
        cv2.destroyAllWindows()

        return render_template('Result.html', pre=predicted_class, result=out, org=org, outi=outi)


@app.route("/predict1", methods=['GET', 'POST'])
def predict1():
    if request.method == 'POST':
        return render_template('Predict.html')


if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)
