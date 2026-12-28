import requests

## Ottawa ArcGIS Map Layers Feature Service
base_url = "https://maps.ottawa.ca/arcgis/rest/services/Hosted/FTTH_Deployment/FeatureServer/0/query"
layers = {
    "Road_Centerlines": "https://maps.ottawa.ca/arcgis/rest/services/Hosted/Roads/FeatureServer/0/query",
    "Building_Footprints": "https://maps.ottawa.ca/arcgis/rest/services/Hosted/Building_Footprints/FeatureServer/0/query",
    "Address_Points": "https://maps.ottawa.ca/arcgis/rest/services/Hosted/Address_Points/FeatureServer/0/query",
    "Zoning": "https://maps.ottawa.ca/arcgis/rest/services/Hosted/Zoning/FeatureServer/0/query",
    "Construction_Forecast": "https://maps.ottawa.ca/arcgis/rest/services/Hosted/Construction_Forecast/FeatureServer/0/query",
    "Barhaven_South_S1_2026": "https://maps.ottawa.ca/arcgis/rest/services/Hosted/Barhaven_South_S1_2026/FeatureServer/0/query",
    "Official_Plan": "https://maps.ottawa.ca/arcgis/rest/services/Hosted/Official_Plan/FeatureServer/0/query",

}

def get_features(layer_name, params, return_geometry=True):
    """
    Get features from the specified layer using the provided parameters.

    Args:
        layer_name (str): The name of the layer to query.
        params (dict): A dictionary of query parameters.
        return_geometry (bool): Whether to return geometry in the response.

    Returns:
        dict: The JSON response from the feature service.
    """
    if layer_name not in layers:
        raise ValueError(f"Layer '{layer_name}' is not available. Available layers: {list(layers.keys())}")

    url = layers[layer_name]
    params['f'] = 'json'
    params['returnGeometry'] = str(return_geometry).lower()

    response = requests.get(url, params=params)
    response.raise_for_status()  # Raise an error for bad responses
    return response.json()

def get_all_features(layer_name, where_clause="1=1", return_geometry=True):
    """
    Get all features from the specified layer using the provided where clause.

    Args:
        layer_name (str): The name of the layer to query.
        where_clause (str): The SQL where clause to filter features.
        return_geometry (bool): Whether to return geometry in the response.

    Returns:
        dict: The JSON response from the feature service.
    """
    params = {
        'where': where_clause,
        'outFields': '*',
        'resultRecordCount': 1000,  # Adjust as needed
    }
    return get_features(layer_name, params, return_geometry)