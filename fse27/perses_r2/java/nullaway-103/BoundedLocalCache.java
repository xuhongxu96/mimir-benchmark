package com.github.benmanes.caffeine.cache;
         class BoundedLocalCache<K, V>                                                                    {
              AccessOrderDeque<Node<K, V>> accessOrderProbationDeque() {
        throw new java.lang.Error();
    }
              long maximum() {
        throw new java.lang.Error();
    }
              long weightedSize() {
        throw new java.lang.Error();
    }
                                       {
        Node       candidate = accessOrderProbationDeque().peekLast();
        while (weightedSize() > maximum())
                candidate = candidate.getPreviousInAccessOrder();
    }
}
