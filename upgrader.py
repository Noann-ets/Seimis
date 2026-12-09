
from game import GameActor

class Upgrader(GameActor):
    def __init__(self, sdk, player_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.sdk = sdk
        self.alive = True

    # Initialisation de l'upgrader
    def init(self):
        self.log("Init upgrader")

        player = self.sdk.get_player_status()

        # Récupérer son premier vaisseau et sa première station
        self.ship_id = player["ships"][0]
        self.station_id = player["stations"][0]

        self.log(f"Vaisseau : {self.ship_id}")
        self.log(f"Station : {self.station_id}")

    # Gestion des messages
    def handle_message(self, src, msg):
        super().handle_message(src, msg)

   
 # Boucle principale
    def loop(self):
        ship = self.sdk.get_ship_status(self.ship_id)

        upgrades = self.sdk.list_ship_upgrades(self.station_id, self.ship_id)
        self.log(f"Upgrades disponibles : {upgrades}")

        return 10