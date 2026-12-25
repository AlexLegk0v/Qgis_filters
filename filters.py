from qgis.core import QgsGeometry, QgsFeatureRequest

def filter_features_by_geometry(source_provider, request: QgsFeatureRequest, filter_geom: QgsGeometry, predicate="intersects"):
    # 1. Подготавливаем быстрый движок GEOS один раз для геометрии фильтра
    engine = QgsGeometry.createGeometryEngine(filter_geom.constGet())
    engine.prepareGeometry()

    # 2. Сужаем запрос базового провайдера по BBox (если это не Disjoint!)
    req = QgsFeatureRequest(request)
    if predicate != "disjoint":
        bbox = filter_geom.boundingBox()
        # Если в исходном request уже был свой FilterRect (например, область видимости экрана), берем их пересечение
        if not req.filterRect().isEmpty():
            bbox = bbox.intersect(req.filterRect())
            if bbox.isEmpty():
                return  # Прямоугольники не пересекаются — объектов точно нет
        req.setFilterRect(bbox)

    # 3. Итерируемся по кандидатам и проверяем точный пространственный предикат
    for feat in source_provider.getFeatures(req):
        if not feat.hasGeometry():
            continue
        
        geom = feat.geometry().constGet()
        
        if predicate == "intersects" and engine.intersects(geom):
            yield feat
        elif predicate == "within" and engine.contains(geom):     # объект внутри фильтра == фильтр содержит объект
            yield feat
        elif predicate == "contains" and engine.within(geom):     # объект содержит фильтр == фильтр внутри объекта
            yield feat
        elif predicate == "disjoint" and engine.disjoint(geom):
            yield feat
