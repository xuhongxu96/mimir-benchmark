package com.github.benmanes.caffeine.cache;
import java.util.LinkedHashSet;
import com.google.common.collect.ImmutableSet;
             class NodeFactoryGenerator {
            ImmutableSet          getFeatures(                        ) {
        var features = new LinkedHashSet<Feature>();
        return ImmutableSet.copyOf(features);
    }
}
