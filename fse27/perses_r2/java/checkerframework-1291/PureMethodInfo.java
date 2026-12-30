package daikon.chicory;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
       class PureMethodInfo                            {
                   Object executePureMethod(Method meth                    ,           Object   argVals)
                                     {
            Object retVal;
            try {
                Object tmp_retVal = meth.invoke(             argVals);
                retVal = tmp_retVal;
            }
              catch (IllegalAccessException e) {
                throw new Error( );
            } catch (InvocationTargetException e) {
                retVal = NonsensicalObject.getInstance();
            }
            return retVal;
        }
}
