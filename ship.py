from game import GameActor
import time
import math

def decide_mod_to_buy(planet):
    res = planet["resources_density"]
    print("Deciding which resource to extract from planet", planet["position"])
    print("iron:", res["iron"])
    print("water:", res["water"])
    print("hydrogen:", res["hydrogen"])
    # More iron -> miner
    if res["iron"] > res["water"] and res["iron"] > res["hydrogen"]:
        return "miner"
    # More water -> pump
    elif res["water"] > res["hydrogen"]:
        return "pump"
    # More gas -> gas_sucker
    else:
        return "gas_sucker"

class Ship(GameActor):
    def __init__(self, sdk, player_id, station_id, ship_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.station_id = station_id
        self.ship_id = ship_id
        self.sdk = sdk
        self.alive = True
        self.status = {
            "upgrading" : False,
            "trading" : False,
        }

    # Ici, j'initialise mon ship
    # Exécuté une seule fois
    def init(self):
        self.log("Init ship")      # Message à afficher dans les logs

    def handle_message(self, src, msg):
        super().handle_message(src, msg)
        if "upgrade_message" in msg and msg["upgrade_message"]["status"] == "upgraded":
            self.set_status("upgrading",False)
            self.log("Upgrade terminer") 

    def GetMarketRessoursesSorted(self):
        listres = []
        total = 0
        getMarketRessources = self.sdk.get_market_prices() # trie les ressources des plus rentables au - rentables
        for res, amnt in getMarketRessources.items():
            total += amnt
            listres.append([res,amnt])
        def myFunc(e):
         return e[1]

        listres.sort(reverse=True,key=myFunc)
        return listres,total



    def SetupRessourcesToMines(self,planet):
        
        getMarketRessources,total = self.GetMarketRessoursesSorted()
        for ressoure in getMarketRessources: # 0:name , 1:marketPrice
            pourcentage =  ressoure[1]/total*100
            maxPourcentage = getMarketRessources[0][1]/total*100 # la valeur maximum pour apres normaliser a 255 , ecart plus precis
            ratio =  math.floor(pourcentage * 254/maxPourcentage ) + 1
            print("resukt",ressoure[0],ratio )
            self.sdk.set_extraction_power_attribution(self.ship_id,ressoure[0],ratio) # prend que des valeurs entiers
        print(self.sdk.get_extraction_power_attribution(self.ship_id))



#         {
#   "ammonia": 15,
#   "brine": 61.49999999999999,
#   "copper": 15,
#   "water": 7.5
# }

        # self, ship_id, res, pow
        # self.sdk.set_extraction_power_attribution()

    #      {
    #   "id": 7503291870926518000,
    #   "position": [
    #     910715877,
    #     2943746665,
    #     2429556346
    #   ],
    #   "resources_density": {
    #     "ammonia": 0.7632780369533454,
    #     "brine": 0.5419695087500913,
    #     "copper": 0.12717496459192157,
    #     "helium": 0.13756621750885434,
    #     "hydrogen": 0.8589502701543914,
    #     "iron": 0.800118892570299,
    #     "oxygen": 0.7282251753431912,
    #     "ozone": 0.12409077885470632,
    #     "sulfuric_acid": 0.4889703402212078,
    #     "titanium": 0.10002020217494922,
    #     "uranium": 0.11023913429344168,
    #     "water": 0.8406334403215164
    #   }
    # },
        # Get Operator levels too

    
    
    def loop(self):
        status = self.sdk.get_player_status()
        station_id = self.station_id
        started_travel = time.time()

        nearest_planet = self.sdk.scan_planets(station_id)[0]

        print("Current status: {} credits, costs: {}, time left before lost: {} secs".format(
            round(status["money"], 2), round(status["costs"], 2), int(status["money"] / (status["costs"] or 1)),
        ))
        if status["money"] <= 0:
            print("You lost")
            return
        if self.status["upgrading"] or self.status["trading"]:
            print("Waiting for "+(self.status["upgrading"] and "Upgrading, " or "")+(self.status["trading"] and "Trading" or ""))
            return 1

        # Go to planet bitch
        costs = self.sdk.travel(self.ship_id, nearest_planet["position"])
        print("Took {}s to travel to planet".format(costs["duration"]))

        # On mine
        prices = self.sdk.get_market_prices()
        self.SetupRessourcesToMines(nearest_planet) # Setup 
        info = self.sdk.start_extraction(self.ship_id)
        # regarder les valeurs proches et regarder si une planete proche a plus de ressources rare donc plus de thune
        stats = info["mining_rate"]
        totpersec = 0
        for res, amnt in stats.items():
            print(f"{res}: {amnt} /sec")
            totpersec += amnt * prices[res]
        print(f"Total: {totpersec} credits / sec")
        print("Time to fill cargo:", info["time_fill_cargo"], "secs")

        # On attends que l'extraction termine
        # Elle se termine automatiquement quand le cargo est plein
        time.sleep(info["time_fill_cargo"])
        self.sdk.wait_until_ship_idle(self.ship_id)

        self.msg.put(ship_message={"status":"ship_ressource","ship_id":self.ship_id,"station_id":self.station_id,"ressources":self.sdk.get_ship_resources(self.ship_id)}) # Message à envoyer aux autres acteurs
        # On retourne à la station, et on décharge le cargo
        result = self.sdk.return_station_and_unload_all(station_id, self.ship_id)
        if "travel" in result:
            print("Took {}s to come back home".format(result["travel"]["duration"]))

        # On vends tout
        self.set_status("trading",True)
        self.msg.put(ship_message={"status":"trading","ship_id":self.ship_id,"station_id":self.station_id}) # Message à envoyer aux autres acteurs
        def good_message(src,msg):
                if src and src == "trader" and  "trader_message" in msg and msg["trader_message"]["status"] == "ressource_sold":
                    return True
                return False
                
        self.waiting_message(good_message,999)
        self.set_status("trading",False)

        diff = time.time()
        self.msg.get(True,5)
        print("waiting :",time.time()-diff)
    
        ended_travel = time.time() - started_travel
        self.msg.put(ship_message={"status":"ship_travel_estimaded","ship_id":self.ship_id,"station_id":self.station_id,"data":ended_travel}) # Message à envoyer aux autres acteurs

        cycletot = 0
        # On achète du carburant et on fait le plein
        got = self.sdk.buy_fuel_for_refuel(station_id, self.ship_id)
        cycletot -= got["removed_money"]
        #print("Bought", got["added_cargo"], "of Fuel for", got["removed_money"], "credits (fees", got["fees"], "credits)")
        self.sdk.refuel_ship(station_id, self.ship_id)

        # On achète des plaques de coque, et on répare la coque
        got = self.sdk.buy_hull_for_repair(station_id, self.ship_id)
        cycletot -= got["removed_money"]
       # print("Bought", got["added_cargo"], "of Hull for", got["removed_money"], "credits (fees", got["fees"], "credits)")
        self.sdk.repair_ship(station_id, self.ship_id)

        # Attente du upgrade
        self.set_status("upgrading",True)
        self.msg.put(ship_message={"status":"upgrade","ship_id":self.ship_id,"station_id":self.station_id}) # Message à envoyer aux autres acteurs
       
        # Rebelotte
        print("Total to stay correcty the ship:", cycletot)
        print("")
        return 0  # J'ai décidé que j'attendrai 1 sec avant la prochaine boucle

def acheter_premier_vaisseau(sdk, player_id, station_id, poste):
    status = sdk.get_player_status()
    ship_id = False


    if len(status["ships"]) == 0:
        # Acheter un vaisseau
        print("Buying first ship")
        all_ships = sdk.shop_list_ship(station_id)
        
        ship = all_ships[0]
        sdk.buy_ship(station_id, ship["id"])
        nearest_planet = sdk.scan_planets(station_id)[0]

        mod = decide_mod_to_buy(nearest_planet)
        print("Buying a", mod, "extraction module")
        mod = sdk.buy_module_on_ship(station_id, ship["id"], mod)

        # On embauche du personnel A RETIRER
        operator = sdk.hire_crew(station_id, "operator")
        sdk.assign_crew_to_ship(station_id, ship["id"], operator["id"], mod["id"])

        pilot = sdk.hire_crew(station_id, "pilot")
        sdk.assign_crew_to_ship(station_id, ship["id"], pilot["id"], "pilot")

       

        ship_id = ship["id"]
    else:
        ship = status["ships"][0]
        ship = sdk.get_ship_status(ship)
        ship_id = ship["id"]
        sdk.return_station_and_unload_all(station_id, ship["id"])
   
    return Ship(sdk, player_id, station_id, ship_id, poste.new(f"ship-{ship_id}"))
