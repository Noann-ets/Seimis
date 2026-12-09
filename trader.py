from game import GameActor

class Trader(GameActor):
    def __init__(self, sdk, player_id, station_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.station_id = station_id
        self.sdk = sdk
        self.alive = True
        self.status = { # a ameliorer prend prendre plusieur ship a la fois 
            "trading":False
        }

    # Ici, j'initialise mon trader
    # Exécuté une seule fois
    def init(self):
        self.log("Init trader")      # Message à afficher dans les logs
        
        trader = self.sdk.hire_crew(self.station_id, "trader")
        self.sdk.assign_trader_to_station(self.station_id, trader["id"])

    # Ici, je gère les messages envoyés par mes compatriotes
    def handle_message(self, src, msg):
        super().handle_message(src, msg)    # LAISSEZ ÇA ICI SVP
        print("fdp",src, msg)
        if msg["ship_message"] and msg["ship_message"]["status"] == "trading":
            self.log("Ship en cours en status Trading , Trader prend le relais")      # Message à afficher dans les logs
            self.status["trading"] = True

    # Ici, le code qui sera appelé en boucle
    # Retourne le nombre de secondes à attendre avant l'exécution
    # de la prochaine boucle
    def loop(self):
        if self.status["trading"]:
            print("ALERTE AU CACAAAAAAAAAAAAAAAAAAA")

        return 1    # J'ai décidé que j'attendrai 1 sec avant la prochaine boucle
