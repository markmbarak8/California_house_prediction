import numpy as np

california_cities = {
    "Los Angeles": [34.0522, -118.2437],
    "San Diego": [32.7157, -117.1611],
    "San Jose": [37.3382, -121.8863],
    "San Francisco": [37.7749, -122.4194],
    "Fresno": [36.7468, -119.7726],
    "Sacramento": [38.5816, -121.4944],
    "Oakland": [37.8044, -122.2711],
    "Irvine": [33.6846, -117.8265],
    "Long Beach": [33.7701, -118.1937],
    "Bakersfield": [35.3733, -119.0187],
    "Anaheim": [33.8366, -117.9143]
}

# the harvestine distance function
def haversine_vectorized(lat1, lon1, lat2, lon2):
    # Convert degrees to radians
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    
    # Differences
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    # Haversine formula
    a = np.sin(dlat/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2.0)**2
    c = 2 * np.arcsin(np.sqrt(a))
    
    # Earth radius in kilometers (use 3956 for miles)
    r = 6371 
    return c * r

def get_price(MedInc,HouseAge,AveRooms,AveBedrms,Population,AveOccup,Latitude,Longitude):
    loaded = np.load("model_params.npz")
    weights = loaded["weights"]
    bias = loaded["bias"]
    HarvestineDist=min([haversine_vectorized(Latitude,Longitude,coords[0],coords[1]) for _,coords in california_cities.items()])
    Population=np.log1p(Population)
    MedInc=np.log1p(MedInc/10000)
    AveRooms=np.log(np.log1p(AveRooms))
    AveBedrms=np.log(np.log1p(AveBedrms))
    AveOccup=np.log(np.log1p(AveOccup))
    HarvestineDist=np.log1p(HarvestineDist)
    input=np.array([MedInc,HouseAge,AveRooms,AveBedrms,Population,AveOccup,HarvestineDist])
    return (bias+input.dot(weights))*100000