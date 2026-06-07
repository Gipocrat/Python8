from pprint import pprint
import json
import requests
from geopy import distance
import folium
from flask import Flask
import os
from dotenv import load_dotenv


def get_stations_info():
    with open('charging_stations_by.json', 'r', encoding='UTF8') as file:
        stations = json.load(file)
        return stations


def get_coordinates(apikey, address):
    url = "https://geocode-maps.yandex.ru/1.x"
    params = {
        "geocode": address,
        "apikey": apikey,
        "format": "json"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    geo_objects = response.json()['response']['GeoObjectCollection']['featureMember']
    
    if not geo_objects:
        return None
    
    location = geo_objects[0]['GeoObject']['Point']['pos']
    longitude, latitude = location.split(" ")

    return latitude, longitude


def start_map():
    with open('index.html') as file:
        return file.read()


def main():
    load_dotenv()
    apikey = os.getenv("APIKEY")
    address = input("Где вы находитесь? ")
    coordinates = get_coordinates(apikey, address)
    stations = get_stations_info()
    all_info_station = []
    for station in stations:
        station_name = station['name']
        latitude = station['latitude']
        longitude = station['longitude']
        coord_station = latitude, longitude
        dist = distance.distance(coordinates, coord_station).km
        info_station = { 'dist': dist, 'title': station_name, 'latitude': latitude, 'longitude': longitude}
        all_info_station.append(info_station)
    sorted_stations = sorted(all_info_station, key=lambda x: x['dist'])[:15]
    m = folium.Map(coordinates, zoom_start=12)
    for sorted_station in sorted_stations:
        folium.Marker(
            location=[sorted_station['latitude'], sorted_station['longitude']],
            tooltip="Click me!",
            popup=sorted_station['title'],
            icon=folium.Icon(icon="cloud"),
        ).add_to(m)
        m.save('index.html')
    app = Flask(__name__)
    app.add_url_rule('/', 'station_map', start_map)
    app.run('0.0.0.0')


if __name__ == '__main__':
    main()
