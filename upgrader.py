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

            # Récupérer les améliorations disponibles
            upgrades = self.sdk.list_ship_upgrades(self.station_id, self.ship_id)

            module_upgrades = self.sdk.list_ship_module_upgrades(
                self.station_id, self.ship_id
            )

            crew_upgrades = self.sdk.list_ship_crew_upgrades(
                self.station_id, self.ship_id
            )

            # Récupérer l'argent du joueur
            player = self.sdk.get_player_status()
            money = player["money"]
            self.log(f"Argent disponible : {player['money']}")

            # Récupérer les rangs actuels du vaisseau
            reactor_rank = ship["reactor_rank"]
            shield_rank = ship["shield_rank"]
            pilot_rank = ship["crew"][str(ship["pilot"])]["rank"]
            cargo_capacity = ship["cargo"]["capacity"]

            # Calculer les améliorations possibles
            reactor = self.sdk.compute_upgrade_ship(
                reactor_rank,
                shield_rank,
                pilot_rank,
                cargo_capacity,
                end_reactor=reactor_rank + 1,
            )

            pilot = self.sdk.compute_upgrade_ship(
                reactor_rank,
                shield_rank,
                pilot_rank,
                cargo_capacity,
                end_pilot=pilot_rank + 1,
            )

            cargo = self.sdk.compute_upgrade_ship(
                reactor_rank,
                shield_rank,
                pilot_rank,
                cargo_capacity,
                end_cargo_capacity=cargo_capacity + 1,
            )

            # Afficher les résultats des calculs
            self.log(f"Calcul réacteur : {reactor}")
            self.log(f"Calcul pilote : {pilot}")
            self.log(f"Calcul cargo : {cargo}")

            # Préparer le choix du module à améliorer
            module_to_upgrade = None

            # POUR chaque module améliorable
            for mod_id, upgrade in module_upgrades.items():

                # Récupérer les informations du module
                module = ship["modules"][mod_id]
                operator_rank = ship["crew"][str(module["operator"])]["rank"]

                # Calculer l'amélioration du module
                module_calc = self.sdk.compute_upgrade_module(
                    module["modtype"],
                    module["rank"],
                    operator_rank,
                    mod_end_rank=module["rank"] + 1,
                    crew_end_rank=operator_rank,
                )

                self.log(f"Calcul module {mod_id} : {module_calc}")

                # Garder le premier module que le joueur peut payer
                if module_to_upgrade is None:
                    if money >= module_calc["module_upgrade_price"]:
                        module_to_upgrade = mod_id

            # CHOISIR UNE SEULE AMELIORATION

            # SI le joueur peut améliorer le réacteur
            if (
                reactor["reactor_upgrade_price"] > 0
                and money >= reactor["reactor_upgrade_price"]
            ):

                self.sdk.buy_ship_upgrade(self.station_id, self.ship_id, "reactor")

                self.log("Réacteur amélioré SIUUU !!")

            # Prévenir le vaisseau que les améliorations sont terminées
            self.msg.put(
                ship_message={
                    "status": "upgraded",
                    "ship_id": self.ship_id,
                    "station_id": self.station_id,
                }
            )

        return 2
