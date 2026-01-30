import tabulate
from datetime import datetime
from escpos.printer import Serial
from typing import TypedDict
from flask import Flask, request
from flask_cors import CORS
from printer_port import find_printer_port


class ProductDict(TypedDict):
    producto: str
    cantidad: float
    precio: float


def to_table(products: list[ProductDict]) -> str:
    products_tab = [
        [p["producto"], p["cantidad"], p["precio"], f"${p['cantidad'] * p['precio']}"]
        for p in products
    ]

    table = tabulate.tabulate(
        products_tab,
        ["Producto", "Cantidad", "Precio", "Importe"],
        tablefmt="simple-grid",
    )

    return table


def print_bill(products: list[ProductDict], printer_port: str):
    date_time = datetime.now().strftime("%d/%m/%Y %H:%M")
    table = to_table(products)

    for _ in range(3):
        printer = Serial(devfile=printer_port)
        printer.set(align="center", bold=True)
        printer.textln("LA NUEVA ESTANCIA")
        printer.textln(date_time)
        printer.ln()
        printer.set(align="center")
        printer.textln(table)
        printer.textln(
            f"TOTAL: ${sum([i['cantidad'] * i['precio'] for i in products])}"
        )
        printer.ln()
        printer.textln("Unase a nuestro grupo de WhatsApp:")
        printer.ln()
        printer.qr(
            "https://chat.whatsapp.com/F1V5cMkfr9E3lRngbviFDp",
            size=6,
            model=2,
            ec=0,
            native=True,
        )
        printer.ln()
        printer.textln("¡Gracias!")
        printer.textln("Vuelva pronto.")
        printer.cut()
        printer.close()


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)

    @app.post("/")
    def post():
        json: list[ProductDict] = request.json

        try:
            printer_port = find_printer_port()

            if not printer_port:
                return {"error": "La impresora 3nStar no fue encontrada."}, 404

            print_bill(json, printer_port)

        except Exception as e:
            return {"error": f"Error intentando crear la factura: {e}"}, 500

        return {"message": "Factura imprimida correctamente."}, 200

    return app
