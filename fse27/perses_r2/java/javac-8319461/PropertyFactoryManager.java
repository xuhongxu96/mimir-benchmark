package io.github.mmm.property.factory;
       interface PropertyFactoryManager {
    default <   P                            > P create(Class<P> propertyType, Class    valueClass             ,                  V  metadata) {
        PropertyFactory factory = getRequiredFactory(propertyType, valueClass);
    }
            <   P                            > PropertyFactory<V, ? extends P> getRequiredFactory(Class<P> propertyType,       V  valueType) {
    }
}
