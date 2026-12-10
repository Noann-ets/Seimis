from game import GameActor

class Trader(GameActor):
    def __init__(self, sdk, player_id, station_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.station_id = station_id
        self.sdk = sdk
        self.alive = True
        self.costPerTravel = None # demander le resulta au ship
        self.secondDuredPerTravel = None
        self.increasePerTravel = None # chip nous dit un environ de tout ce qu'il envoie
        self.status = { # a ameliorer prend prendre plusieur ship a la fois 
            "trading":False
        }

    
    def init(self):
        self.log("Init trader")      
        
        trader = self.sdk.hire_crew(self.station_id, "trader")
        self.sdk.assign_trader_to_station(self.station_id, trader["id"])
    def sellRessource(self):
          print("ALERTE AU CACAAAAAAAAAAAAAAAAAAA")
          cycletot = 0
          for res, amnt in self.sdk.get_station_resources( self.station_id).items():
            if res in [ "fuel", "hull" ]:
                continue
            stationtest = self.sdk.get_station_status( self.station_id)
            got = self.sdk.sell_resource( self.station_id, res, amnt)
            print("Sold", amnt, "of", res, "for", got["added_money"], "credits (fees", got["fees"], "credits)")
            cycletot += got["added_money"]
            self.msg.put(trader_message={"status":"ressource_sold","station_id":self.station_id}) # Message à envoyer aux autres acteurs

          print(f"\033[92m+ \033[91m{cycletot}\033[0m")
    
    def handle_message(self, src, msg):
        super().handle_message(src, msg)  
        print("fdp",src, msg)
        if "ship_message" in msg :
            match msg["ship_message"]["status"]:
                case "trading":
                    self.log("Ship en cours en status Trading , Trader prend le relais") 
                    self.sellRessource()    
                case "ship_ressource":
                    ressources = msg["ship_message"]['ressources']
                    total = 0
                    fee = self.sdk.get_fee_rate(self.station_id)["fee_rate"]
                    ressources_prices = self.sdk.get_market_prices()
                    for res, amnt in ressources.items():
                        
                        total +=(amnt *  ressources_prices[res] * (1 - fee)) * 0.97 # marge de sécurité -3% code source clamp 0.3
                    self.increasePerTravel = total
                    print(f"\033[92m {self.increasePerTravel}$\033[0m")
                case "ship_travel_estimaded":
                    self.secondDuredPerTravel =  msg["ship_message"]['data']
                    print(str(self.secondDuredPerTravel)+" seconds")


                    
            
        

   
    def loop(self):
       # print(self.sdk.get_station_resource_quantity_remaining(self.station_id))
        player_status =  self.sdk.get_player_status()
        player_money = player_status["money"]
        player_cost = player_status["costs"]
        print(self.sdk.total_all_crew_wages())
        print(f"\033[92m {player_money}$\033[0m")
        

        return 5    # J'ai décidé que j'attendrai 1 sec avant la prochaine boucle
