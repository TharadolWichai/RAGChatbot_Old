from flask import Flask, request, render_template
from main_astradb import manual_qa_chain  # นำเข้า manual_qa_chain จาก main_astradb.py

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        question = request.form['question']
        # ใช้ manual QA chain แทน (AstraDB version)
        answer = manual_qa_chain(question)
        return render_template('index.html', question=question, answer=answer)
    return render_template('index.html')

if __name__ == '__main__':
    print("🌐 Starting Flask App with AstraDB backend...")
    app.run(debug=True)
