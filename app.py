from flask import Flask, request, render_template
from main import manual_qa_chain  # นำเข้า manual_qa_chain จาก main.py

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        question = request.form['question']
        # ใช้ manual QA chain แทน
        answer = manual_qa_chain(question)
        return render_template('index.html', question=question, answer=answer)
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)