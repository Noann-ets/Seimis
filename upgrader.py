from game import GameActor

class Upgrader(GameActor):
    def __init__(self, sdk, player_id,station_id,ship_id,msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.station_id = station_id
        self.ship_id = ship_id
        self.sdk = sdk
        self.alive = True

    # Ici, j'initialise mon upgrader
    # Exécuté une seule fois
    def init(self):
        self.log("Init upgrader")      # Message à afficher dans les logs

    # Ici, je gère les messages envoyés par mes compatriotes
    def handle_message(self, src, msg):
        super().handle_message(src, msg)    # LAISSEZ ÇA ICI SVP

    # Ici, le code qui sera appelé en boucle
    # Retourne le nombre de secondes à attendre avant l'exécution
    # de la prochaine boucle
    def loop(self):

        upgrades = self.sdk.list_ship_upgrades(self.station_id, self.station_id)
        self.msg.put(upgrades="Upgrades Disponibles") # Message à envoyer aux autres acteurs

        return 10
        # J'ai décidé que j'attendrai 1 sec avant la prochaine boucle


