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
          print(f"\033[92m+ \033[91m{cycletot}\033[0m")
    
    def handle_message(self, src, msg):
        super().handle_message(src, msg)  
        print("fdp",src, msg)
        if msg["ship_message"] and msg["ship_message"]["status"] == "trading":
            self.log("Ship en cours en status Trading , Trader prend le relais") 
            self.sellRessource()    

   
    def loop(self):
        print(self.sdk.get_station_resource_quantity_remaining(self.station_id))
        
        

        return 1    # J'ai décidé que j'attendrai 1 sec avant la prochaine boucle
