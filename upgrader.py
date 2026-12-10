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
        # SI une amélioration est demandée
        if self.upgrade_requested:
            self.upgrade_requested = False

            # Récupérer les informations du vaisseau
            ship = self.sdk.get_ship_status(self.ship_id)
            self.log(f"Informations du vaisseau : {ship}")

            # Récupérer les améliorations classiques disponibles
            upgrades = self.sdk.list_ship_upgrades(self.station_id, self.ship_id)
            self.log(f"Upgrades disponibles : {upgrades}")

            # Récupérer l'argent du joueur
            player = self.sdk.get_player_status()

            # SI le joueur a assez d'argent pour le cargo
            if player["money"] >= upgrades["cargo"]["price"]:
                # Acheter une amélioration de cargo
                self.sdk.buy_ship_expansion(self.station_id, self.ship_id, "cargo", 1)
                self.log("Cargo Amélioré SIUUU !!")
            else:
                self.log("Pas assez d'argent MSKN")

            # Récupérer les améliorations de modules disponibles
            module_upgrades = self.sdk.list_ship_module_upgrades(
                self.station_id, self.ship_id
            )
            self.log(f"Amélioration des modules disponibles : {module_upgrades}")

            # POUR chaque module améliorable
            for mod_id, upgrade in module_upgrades.items():

                # SI le joueur a assez d'argent
                if player["money"] >= upgrade["price"]:

                    # Améliorer le module
                    self.sdk.upgrade_ship_module(self.station_id, self.ship_id, mod_id)
                    self.log(f"Module {upgrade['module-type']} amélioré SIUUU !!")

                    # Arrêter après une amélioration
                    break

            reactor_price = upgrades["reactor"]["price"]
            if player["money"] >= reactor_price:

                self.sdk.buy_ship_upgrade(self.station_id, self.ship_id, "reactor")

                self.log("Réacteur amélioré Siuu")

            else:
                self.log("Pas assez d'argent Réacteur mskn")

            # Récupérer les informations du vaisseau
            ship = self.sdk.get_ship_status(self.ship_id)
            self.log(f"Informations du vaisseau : {ship}")

            # Récupérer les améliorations de l'équipage disponibles
            crew_upgrades = self.sdk.list_ship_crew_upgrades(
                self.station_id, self.ship_id
            )

            self.log(f"Amélioration des Crews disponibles : {crew_upgrades}")

            # POUR chaque membre de l'équipage
            for crew_id, crew_upgrade in crew_upgrades.items():

                # SI le membre est le pilote
                if crew_upgrade.get("member-type") == "pilot":

                    # Récupérer l'argent actuel du joueur
                    player = self.sdk.get_player_status()

                    # SI le joueur a assez d'argent
                    if player["money"] >= crew_upgrade["price"]:

                        # Améliorer le pilote
                        self.sdk.upgrade_ship_crew(
                            self.station_id, self.ship_id, crew_id
                        )

                        # Récupérer les nouvelles informations du vaisseau
                        ship = self.sdk.get_ship_status(self.ship_id)

                        # Afficher le nouveau rang du pilote
                        self.log(
                            f"Nouveau rang du pilote : {ship['crew'][crew_id]['rank']}"
                        )
                        self.log("Pilote amélioré SIUUU !!")

                    else:
                        self.log("Pas assez d'argent pour améliorer le pilote")

                    # Arrêter après avoir traité le pilote
                    break

            # Prévenir le vaisseau que les améliorations sont terminées
            self.msg.put(
                ship_message={
                    "status": "upgraded",
                    "ship_id": self.ship_id,
                    "station_id": self.station_id,
                }
            )

        return 2
