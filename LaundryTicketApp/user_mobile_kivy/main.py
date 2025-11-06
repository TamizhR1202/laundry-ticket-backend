from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
import requests, webbrowser

KV = """
ScreenManager:
    LoginScreen:
    HomeScreen:

<LoginScreen>:
    name: "login"
    BoxLayout:
        orientation: "vertical"
        padding:20
        spacing:10
        Label: text: "Laundry Ticket - Login"
        TextInput: id: login_id, hint_text:"Login ID"
        TextInput: id: password, hint_text:"Password", password: True
        Button: text:"Login", on_press: app.do_login(login_id.text, password.text)
        Button: text:"Register", on_press: app.root.current = "register" if False else app.show_register()  # placeholder

<HomeScreen>:
    name: "home"
    BoxLayout:
        orientation: "vertical"
        Label: text: "Tickets"
        ScrollView:
            GridLayout: id: tickets_layout, cols:1, size_hint_y: None
                height: self.minimum_height
        Button: text:"Refresh", on_press: app.load_tickets()
"""

class LoginScreen(Screen): pass
class HomeScreen(Screen): pass

class TicketApp(App):
    def build(self):
        self.api_base = "http://<YOUR_BACKEND_HOST>:8000"
        self.sm = Builder.load_string(KV)
        return self.sm

    def do_login(self, login_id, password):
        data = {"username": login_id, "password": password}
        r = requests.post(f"{self.api_base}/token", data=data)
        if r.status_code == 200:
            token = r.json().get("access_token")
            self.token = token
            self.root.current = "home"
            self.load_tickets()
        else:
            print("Login failed", r.text)

    def load_tickets(self):
        headers = {"Authorization": f"Bearer {getattr(self,'token','')}"}
        r = requests.get(f"{self.api_base}/tickets", headers=headers)
        if r.status_code == 200:
            tickets = r.json()
            layout = self.root.get_screen("home").ids.tickets_layout
            layout.clear_widgets()
            from kivy.uix.button import Button
            for t in tickets:
                btn = Button(text=f"{t['ticket_no']} - Rs {t['price']} - {t['status']}", size_hint_y=None, height=60)
                btn.bind(on_press=lambda inst, tn=t['ticket_no']: self.show_ticket_detail(tn))
                layout.add_widget(btn)

    def show_ticket_detail(self, ticket_no):
        headers = {"Authorization": f"Bearer {getattr(self,'token','')}"}
        r = requests.get(f"{self.api_base}/tickets/{ticket_no}", headers=headers)
        if r.status_code == 200:
            t = r.json()
            # For demo: prompt buy
            from kivy.uix.popup import Popup
            from kivy.uix.boxlayout import BoxLayout
            box = BoxLayout(orientation='vertical')
            box.add_widget(Button(text=f"Buy Rs {t['price']}", on_press=lambda x: self.buy_ticket(ticket_no)))
            box.add_widget(Button(text="Close", on_press=lambda x: popup.dismiss()))
            popup = Popup(title=f"Ticket {ticket_no}", content=box, size_hint=(.8,.5))
            popup.open()

    def buy_ticket(self, ticket_no):
        # ask for UPI ID from user - for demo use stored UPI
        buyer_upi = "user@upi"
        buyer_login = "demo_user"
        data = {"buyer_login": buyer_login, "buyer_upi": buyer_upi}
        r = requests.post(f"{self.api_base}/tickets/{ticket_no}/buy", data=data)
        if r.status_code == 200:
            upi_link = r.json().get("upi_link")
            webbrowser.open(upi_link)
            print("Open UPI app to pay")
        else:
            print("Buy failed", r.text)

    def show_register(self):
        print("Open register flow - not implemented in this skeleton")
 
