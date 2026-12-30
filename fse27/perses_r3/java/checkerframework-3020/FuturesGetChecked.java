import static java.util.Objects.requireNonNull;
      class FuturesGetChecked {
    interface GetCheckedTypeValidator {
    }
           GetCheckedTypeValidator weakSetValidator() {
        throw new java.lang.Error();
    }
                     String CLASS_VALUE_VALIDATOR_NAME       ;
               GetCheckedTypeValidator getBestValidator() {
            try {
                Class    theClass = Class.forName(CLASS_VALUE_VALIDATOR_NAME);
                return (GetCheckedTypeValidator) requireNonNull(theClass.getEnumConstants())[0];
            } catch (Throwable t) {
                return weakSetValidator();
            }
        }
}
