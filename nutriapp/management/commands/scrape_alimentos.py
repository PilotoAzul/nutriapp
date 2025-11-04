import requests
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from nutriapp.models import AlimentoExterno
from requests.exceptions import RequestException

# --- Comando de Django: Eroski Consumer ---
class Command(BaseCommand):
    help = 'Rastrea (scrape) la tabla nutricional de frutas de Eroski Consumer.'

    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    }
    PROXIES = {} 

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Iniciando rastreo de alimentos en Eroski Consumer...'))
        data_scraped = 0
        
        # URL fija (solo usaremos una tabla de frutas, sin paginación por ahora)
        URL = 'https://frutas.consumer.es/pera/propiedades' 
        
        session = requests.Session()
        session.headers.update(self.HEADERS)
        
        # Borramos todos los alimentos externos anteriores para empezar de nuevo, si es necesario
        # AlimentoExterno.objects.all().delete()
        #existing_links = set(AlimentoExterno.objects.values_list('enlace', flat=True))

        try:
            response = session.get(URL, proxies=self.PROXIES, timeout=30)
            response.raise_for_status() 
            html = response.content
            soup = BeautifulSoup(html, 'html.parser')
            
            # **SELECTOR PRINCIPAL:** Buscamos la tabla con los datos de las frutas.
            # En Eroski Consumer, la tabla suele tener la clase 'zebra' o estar en el 'content'
            
            table = soup.find('table')
            nombre_fruta = soup.find('h1', {'class': 'h3 d-inline'}).text.strip() if soup.find('h1') else 'Fruta Desconocida'
            
            if not table:
                self.stdout.write(self.style.ERROR('No se encontró la tabla de datos nutricionales con la clase "td-data".'))
                return
            
            # Iteramos sobre las filas de la tabla (saltando el encabezado [0])
            rows = table.find_all('tr')[1:] 
            
            for row in rows:
                try:
                    # Las celdas de la fila (td) contienen los datos.
                    cells = row.find_all('td')
                    
                    if len(cells) < 2:
                        # Saltar si la fila no tiene suficientes columnas
                        continue 
                   
                        
                    # Los índices corresponden a: Nombre [0], Energía(Kcal) [1], Carbohidratos [3], Proteínas [4], Grasas [5]
                    name  = nombre_fruta
                    name_property = cells[0].text.strip()
                    values_str = cells[1].text.strip()

                    #hidratos_str = cells[3].text.strip()
                    #proteinas_str = cells[4].text.strip()
                    #grasas_str = cells[5].text.strip()
                    print('data de la tabla', name_property, values_str,  name)
                    # 2. Guardar en la base de datos
                    
                    def safe_float(value_str):
                        """Convierte el string a float, manejando comas y errores."""
                        if value_str:
                            try:
                                # Reemplaza la coma por punto (formato decimal español a Python)
                                return float(value_str.replace(',', '.'))
                            except ValueError:
                                return None
                        return None
                        
                    AlimentoExterno.objects.create(
                        nombre=name,
                        propiedades=name_property,
                        valores=safe_float(values_str),
                    )
                    data_scraped += 1
                    self.stdout.write(f'Guardado: {name} ({values_str} )')

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error procesando la fila de alimento: {e}'))
                    
        except RequestException as e:
            self.stdout.write(self.style.ERROR(f'Error de conexión o timeout general: {e}'))
            
        self.stdout.write(self.style.SUCCESS(f'Rastreo finalizado. Total de alimentos guardados: {data_scraped}'))