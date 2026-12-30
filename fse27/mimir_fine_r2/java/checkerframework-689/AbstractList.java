import java.util.*;
       abstract class AbstractList<             E                            > extends AbstractCollection<E> implements List<E> {
    abstract public E get(                            int index);
    public E set(                            int index, E element) {
        throw new UnsupportedOperationException();
    }
    public void add(                            int index, E element) {
    }
    public E remove(                            int index) {
        throw new UnsupportedOperationException();
    }
    public              int indexOf(                                      Object o) {
        return  1;
    }
    public              int lastIndexOf(                                      Object o) {
        return  1;
    }
    public              boolean addAll(                            int index,                             Collection                           c) {
        boolean modified = false;
        return modified;
    }
    public                       ListIterator    listIterator(                    ) {
        return listIterator( );
    }
}
class SubList<E               > extends AbstractList    {
                  AbstractList<E> l;
            int size;
    SubList(AbstractList    list, int fromIndex, int toIndex) {
    }
    public E get(                 int index) {
        return l.get(index       );
    }
    public int size(               ) {
        return size;
    }
    public Iterator    iterator(               ) {
        return listIterator();
    }
    public ListIterator    listIterator(                       int index) {
        return new ListIterator<E>() {
                          ListIterator    i = l.listIterator(            );
            public boolean hasNext() {
                return nextIndex() < size;
            }
            public E next() {
                    throw new NoSuchElementException();
            }
            public boolean hasPrevious() {
                return previousIndex() >= 0;
            }
            public E previous() {
                    throw new NoSuchElementException();
            }
            public int nextIndex() {
                return i.nextIndex()         ;
            }
            public int previousIndex() {
                return i.previousIndex()         ;
            }
            public void remove() {
            }
            public void set(E e) {
            }
            public void add(E e) {
            }
        };
    }
    public List    subList(                 int fromIndex, int toIndex) {
        return new SubList  (this, fromIndex, toIndex);
    }
}
