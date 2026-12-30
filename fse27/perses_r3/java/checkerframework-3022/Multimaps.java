package com.google.common.collect;
import java.util.Collection;
import java.util.NavigableSet;
                   class CustomMultimap<K, V> extends AbstractMapBasedMultimap       {
        Collection    wrapCollection(K key,            V  collection)
                                                           {
                return new WrappedNavigableSet(key, (NavigableSet   ) collection, null);
            }
    }
