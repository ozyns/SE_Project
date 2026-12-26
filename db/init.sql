CREATE TABLE articles (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);
CREATE TABLE subscribers (
    id SERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT now()
);
INSERT INTO articles (title, content) VALUES
('Bienvenue', 'Premier article de la newsletter.'),
('Vie du campus', 'Les prochains événements de l''institut.');