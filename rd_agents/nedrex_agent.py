import requests
BASE='https://api.nedrex.net'
class NeDRexAgent:
    def neighbors(self,node_id,node_type):
        return requests.get(f'{BASE}/neighbors/{node_type}/{node_id}').json()
