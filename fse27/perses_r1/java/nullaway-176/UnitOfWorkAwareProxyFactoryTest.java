package io.dropwizard.hibernate;
import org.hibernate.Session;
import org.hibernate.SessionFactory;
import org.junit.Before;
       class UnitOfWorkAwareProxyFactoryTest {
            SessionFactory sessionFactory;
    @Before
           void setUp() throws Exception {
        try (Session session = sessionFactory.openSession()) {
        }
    }
}
