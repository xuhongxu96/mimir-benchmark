package com.google.common.collect;
import org.checkerframework.checker.nullness.qual.Nullable;
             class MutableClassToInstanceMap                            extends ForwardingMap                                                                   {
                   <B                        > Entry                                  checkedEntry(Entry                                  entry) {
        return new ForwardingMapEntry<Class             , @Nullable B>() {
            protected Entry                                  delegate() {
                return entry;
            }
        };
    }
}
