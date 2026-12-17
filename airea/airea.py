import csv,math,random
from pathlib import Path

def stations(path="stations.csv"):
    with Path(path).open() as handle:
        rows=list(csv.DictReader(handle))
    for row in rows:row["latitude"]=float(row["latitude"]);row["longitude"]=float(row["longitude"])
    if len({row["code"] for row in rows})!=len(rows):raise ValueError("duplicate station")
    return rows

def distance_km(a,b):
    lat1,lon1,lat2,lon2=map(math.radians,(a[0],a[1],b[0],b[1]));dlat=lat2-lat1;dlon=lon2-lon1;value=math.sin(dlat/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 12742*math.asin(math.sqrt(value))

def synthetic_measurements(rows,seed=86,hours=24):
    rng=random.Random(seed);result=[]
    for hour in range(hours):
        for station in rows:
            spatial=22+85*(station["longitude"]+74.03)*-1+18*(4.78-station["latitude"]);cycle=7*math.sin((hour-7)*math.pi/12);value=max(3,spatial+cycle+rng.gauss(0,1.8));result.append({"hour":hour,"code":station["code"],"pm25":round(value,3),"synthetic":True})
    return result

def estimate(point,hour,rows,measurements,exclude=None):
    values=[]
    for station in rows:
        if station["code"]==exclude:continue
        distance=max(.25,distance_km(point,(station["latitude"],station["longitude"])));measurement=next(x["pm25"] for x in measurements if x["hour"]==hour and x["code"]==station["code"]);values.append((1/distance**2,measurement,distance))
    total=sum(weight for weight,_,_ in values);prediction=sum(weight*value for weight,value,_ in values)/total;spread=math.sqrt(sum(weight*(value-prediction)**2 for weight,value,_ in values)/total)
    return {"pm25":prediction,"spread":spread,"nearest_km":min(distance for _,_,distance in values)}

def routes():
    return {"east":[(4.6907,-74.0825),(4.704,-74.061),(4.71035,-74.0304)],"central":[(4.6907,-74.0825),(4.722,-74.081),(4.7612,-74.0935)],"west":[(4.6907,-74.0825),(4.716,-74.108),(4.7358,-74.1259)]}

def exposure(points,start_hour,rows,measurements,minutes_per_segment=20):
    estimates=[estimate(point,min(23,start_hour+index*minutes_per_segment//60),rows,measurements) for index,point in enumerate(points)];hours=minutes_per_segment/60
    return {"exposure":sum(x["pm25"]*hours for x in estimates),"mean_spread":sum(x["spread"] for x in estimates)/len(estimates),"max_nearest_km":max(x["nearest_km"] for x in estimates)}
