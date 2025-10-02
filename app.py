## Flask App Routing
from flask import Flask, render_template, request
import requests
from datetime import datetime
app = Flask(__name__) #Initialise flask application

def get_forecast_min_max(city_name, api_key):
    """Get today's real min/max temperatures from 5-day forecast"""
    try:
        forecast_url = f'https://api.openweathermap.org/data/2.5/forecast?q={city_name}&units=metric&APPID={api_key}'
        forecast_response = requests.get(forecast_url).json()
        
        if forecast_response.get('cod') == '200':
            today = datetime.now().strftime('%Y-%m-%d')
            today_temps = []
            
            # Get all temperatures for today from forecast
            for item in forecast_response['list']:
                forecast_date = item['dt_txt'][:10]  # Extract date part
                if forecast_date == today:
                    today_temps.append(item['main']['temp'])
            
            if today_temps:
                return min(today_temps), max(today_temps)
        
        return None, None
    except:
        return None, None

@app.route('/', methods=['GET','POST'])
def index():
    if request.method == 'POST':
        city_name = request.form['name']

        api_key = '834c99aeadfcf4750205baad7b813be6'
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city_name}&units=metric&APPID={api_key}'
        
        try:
            response = requests.get(url).json()
            
            if response.get('cod') == 200:
                # Current weather data
                temp = response['main']['temp']
                weather = response['weather'][0]['description']
                icon = response['weather'][0]['icon']
                
                # Get forecast-based min/max for today
                forecast_min, forecast_max = get_forecast_min_max(city_name, api_key)
                
                # Use forecast data if available, otherwise fall back to current weather min/max
                min_temp = forecast_min if forecast_min is not None else response['main']['temp_min']
                max_temp = forecast_max if forecast_max is not None else response['main']['temp_max']
                
                # Last updated time (convert from UTC timestamp)
                last_updated = datetime.fromtimestamp(response['dt']).strftime('%B %d, %Y at %I:%M %p')
                
                return render_template('index.html', 
                                     temp=temp, 
                                     weather=weather, 
                                     min_temp=min_temp, 
                                     max_temp=max_temp, 
                                     icon=icon, 
                                     city_name=city_name,
                                     last_updated=last_updated,
                                     forecast_used=forecast_min is not None)
            else:
                return render_template('index.html', error=f"City '{city_name}' not found!")
        
        except Exception as e:
            return render_template('index.html', error="Error fetching weather data!")
    else:
        return render_template('index.html')


if __name__=='__main__':
    app.run(debug=True)

