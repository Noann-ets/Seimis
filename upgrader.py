from game import GameActor

class Upgrader(GameActor):
    def __init__(self, sdk, player_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.sdk = sdk
        self.alive = True

    def init(self):
        self.log("Init upgrader")
        self.upgrade_requested = False

    def handle_message(self, src, msg):

        super().handle_message(src, msg)

        if "ship_message" in msg:
            if msg["ship_message"]["status"] == "upgrade":
                self.ship_id = msg["ship_message"]["ship_id"]
                self.station_id = msg["ship_message"]["station_id"]
                self.upgrade_requested = True
                self.log("Demande d'upgrade reçue !")

    def loop(self):
        if self.upgrade_requested:
            self.upgrade_requested = False

            ship = self.sdk.get_ship_status(self.ship_id)
            self.log(f"Informations du vaisseau : {ship}")

            upgrades = self.sdk.list_ship_upgrades(self.station_id, self.ship_id)
            self.log(f"Upgrades disponibles : {upgrades}")

            player = self.sdk.get_player_status()

            if player["money"] >= upgrades ["cargo"]["price"]:
                self.sdk.buy_ship_expansion(self.station_id, self.ship_id, "cargo",1)
                self.log("Cargo Amélioré SIUUU !!")

            else :
                self.log("Pas assez d'argent MSKN")



            module_upgrades = self.sdk.list_ship_module_upgrades(
                self.station_id, self.ship_id
            )

            self.log(f"Amélioration des modules disponibles ; {module_upgrades}")




             # Prévenir le vaisseau que les améliorations sont terminées
            self.msg.put(upgrades_message={
                "status": "upgraded",
                "ship_id": self.ship_id,
                "station_id": self.station_id
            })

        return 2