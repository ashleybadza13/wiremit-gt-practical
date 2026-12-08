INSERT INTO customers (id, name, email) VALUES
 (1, 'Amina Moyo', 'amina@example.test'),
 (2, 'Tawanda Dube', 'tawanda@example.test'),
 (3, 'Rudo Ncube', 'rudo@example.test')
ON CONFLICT (id) DO NOTHING;

INSERT INTO recipients (id, customer_id, name) VALUES
 (1, 1, 'Kuda Moyo'), (2, 1, 'Tariro Moyo'),
 (3, 2, 'Nyasha Dube'), (4, 2, 'Farai Dube')
ON CONFLICT (id) DO NOTHING;

INSERT INTO transfers (id, customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
 (1, 1, 1, 10.00, 2.00, 12.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '2 hours'),
 (2, 1, 2, 50.00, 2.00, 52.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '1 day'),
 (3, 1, 1, 100.00, 3.00, 103.00, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '4 days'),
 (4, 1, 2, 66.67, 2.00, 68.67, 'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '20 days'),
 (5, 2, 3, 1000.00, 30.00, 1030.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '3 hours'),
 (6, 2, 4, 25.00, 2.00, 27.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '2 days'),
 (7, 2, 3, 75.00, 2.25, 77.25, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '35 days'),
 (8, 2, 4, 200.00, 6.00, 206.00, 'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '6 days'),
 (9, 1, 1, 300.00, 9.00, 309.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '30 minutes'),
 (10, 2, 3, 150.00, 4.50, 154.50, 'PAID', CURRENT_TIMESTAMP - INTERVAL '12 days')
ON CONFLICT (id) DO NOTHING;
