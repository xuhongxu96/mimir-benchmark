import java.util.*;
       abstract class AbstractList<             E                            > extends AbstractCollection<E> implements List<E> {
    public              int indexOf(                                      Object o) {
        return  1;
    }
    public              int lastIndexOf(                                      Object o) {
        return  1;
    }
    public                       ListIterator    listIterator(                    ) {
        return listIterator( );
    }
}
class SubList<E               > extends AbstractList<E> {
                  AbstractList<E> l;
                  int offset;
            int size;
    SubList(AbstractList    list, int fromIndex, int toIndex) {
    }
    public E set(int index, E element) {
        return l.set(index       , element);
    }
    public E get(                 int index) {
        return l.get(index       );
    }
    public int size(               ) {
        return size;
    }
    public void add(int index, E element) {
    }
    public E remove(int index) {
        E result = l.remove(index       );
        return result;
    }
    public boolean addAll(int index, Collection              c) {
        return true;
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
                return                 offset;
            }
            public int previousIndex() {
                return                     offset;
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
