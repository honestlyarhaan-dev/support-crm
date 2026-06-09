from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100))
    customer_email = db.Column(db.String(100))
    subject = db.Column(db.String(200))
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="Open")




@app.route("/")
def home():

    search = request.args.get("search")
    status = request.args.get("status")

    query = Ticket.query

    if search:
        query = query.filter(
            Ticket.customer_name.contains(search) |
            Ticket.customer_email.contains(search) |
            Ticket.subject.contains(search)
        )

    if status:
        query = query.filter_by(status=status)

    tickets = query.all()

    return render_template(
        "index.html",
        tickets=tickets
    )


@app.route("/create", methods=["GET", "POST"])
def create_ticket():

    if request.method == "POST":

        ticket = Ticket(
            customer_name=request.form["customer_name"],
            customer_email=request.form["customer_email"],
            subject=request.form["subject"],
            description=request.form["description"],
            status="Open"
        )

        db.session.add(ticket)
        db.session.commit()

        return redirect("/")

    return render_template("create.html")


@app.route("/ticket/<int:id>")
def ticket_details(id):

    ticket = Ticket.query.get_or_404(id)

    return render_template(
        "ticket_details.html",
        ticket=ticket
    )


@app.route("/update-status/<int:id>/<status>")
def update_status(id, status):

    ticket = Ticket.query.get_or_404(id)

    ticket.status = status

    db.session.commit()

    return redirect(f"/ticket/{id}")


@app.route("/delete/<int:id>")
def delete_ticket(id):

    ticket = Ticket.query.get_or_404(id)

    db.session.delete(ticket)

    db.session.commit()

    return redirect("/")


import os

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)