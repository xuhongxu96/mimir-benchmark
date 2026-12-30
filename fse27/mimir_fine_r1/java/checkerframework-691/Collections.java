import java.util.*;
       class Collections {
                   class UnmodifiableMap                                        {
        UnmodifiableMap(Map                           m) {
        }
    }
           class UnmodifiableSortedMap               extends UnmodifiableMap                                                       {
        UnmodifiableSortedMap(SortedMap                 m) {super(m);         }
    }
           class UnmodifiableNavigableMap               extends UnmodifiableSortedMap                                                          {
                       class EmptyNavigableMap<K,V> extends UnmodifiableNavigableMap                                         {
            EmptyNavigableMap()                       { super(new TreeMap     ()); }
        }
                             EmptyNavigableMap<?,?> EMPTY_NAVIGABLE_MAP =
            new EmptyNavigableMap<>();
        UnmodifiableNavigableMap(NavigableMap                 m)
                                                            {super(m);        }
    }
}
