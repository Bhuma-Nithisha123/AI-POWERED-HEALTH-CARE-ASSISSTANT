from flask import Flask, render_template, redirect, url_for, flash, request, session, jsonify
import mysql.connector, joblib, os


app = Flask(__name__)
app.secret_key = 'healthcare' 

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    port="3306",
    database='healthcare'
)

mycursor = mydb.cursor()

def executionquery(query,values):
    mycursor.execute(query,values)
    mydb.commit()
    return

def retrivequery1(query,values):
    mycursor.execute(query,values)
    data = mycursor.fetchall()
    return data

def retrivequery2(query):
    mycursor.execute(query)
    data = mycursor.fetchall()
    return data



@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        c_password = request.form['c_password']

        if password == c_password:
            query = "SELECT email FROM users"
            email_data = retrivequery2(query)
            email_data_list = []
            for i in email_data:
                email_data_list.append(i[0])

            if email not in email_data_list:
                query = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)"
                values = (name, email, password)
                executionquery(query, values)

                return render_template('login.html', message="Successfully Registered!")
            return render_template('register.html', message="This email ID is already exists!")
        return render_template('register.html', message="Conform password is not match!")
    return render_template('register.html')


@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        query = "SELECT email FROM users"
        email_data = retrivequery2(query)
        email_data_list = []
        for i in email_data:
            email_data_list.append(i[0])

        if email in email_data_list:
            query = "SELECT * FROM users WHERE email = %s"
            values = (email,)
            password__data = retrivequery1(query, values)
            if password == password__data[0][3]:
                session["user_email"] = email
                session["user_id"] = password__data[0][0]
                session["user_name"] = password__data[0][1]

                return redirect("/home")
            return render_template('login.html', message= "Invalid Password!!")
        return render_template('login.html', message= "This email ID does not exist!")
    return render_template('login.html')



@app.route('/home')
def home():
    return render_template('home.html')


########################################################################################################################
################################################# CHATBOT SECTION ######################################################
########################################################################################################################

import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
chatbot_model = genai.GenerativeModel(
    model_name="gemini-1.5-pro-latest",
    system_instruction = (
    "You are a health care medicine advisor. Ask about symptoms, predict disease, recommend some medicines"
))


# Initialize chat session
chat_session = chatbot_model.start_chat(history=[])


# Format chatbot response with indentation and line breaks
def format_museum_response(raw_response):
    lines = raw_response.split('. ')
    formatted_lines = []
    indent = "    "

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith('**For'):
            formatted_lines.append(f"\n{line}\n")
        elif line.startswith('* **'):
            formatted_lines.append(f"{indent}{line}\n")
        elif line.startswith('*'):
            formatted_lines.append(f"{indent}{indent}{line}\n")
        else:
            formatted_lines.append(f"{line}.\n")

    return ''.join(formatted_lines).strip()


@app.route('/send_message', methods=['POST'])
def send_message():
    user_message = request.json.get('message', '')
    if user_message:
        # Add user message to chat history
        chat_session.send_message(user_message)
        # Get the assistant's response
        response = chat_session.history[-1].parts[0].text
        formatted_response = format_museum_response(response)
        return jsonify({'response': formatted_response})
    return jsonify({'response': 'I didn\'t understand that. Could you please try again?'})

@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')



if __name__ == '__main__':
    app.run(debug = True)