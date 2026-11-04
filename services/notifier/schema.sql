-- Central library database (PostgreSQL). The notifier only reads loans and
-- writes notices.
CREATE TABLE members (
    id    text PRIMARY KEY,
    name  text NOT NULL,
    email text NOT NULL
);

CREATE TABLE books (
    isbn   text PRIMARY KEY,
    title  text NOT NULL,
    author text NOT NULL
);

CREATE TABLE loans (
    id          bigserial PRIMARY KEY,
    member_id   text NOT NULL REFERENCES members (id),
    isbn        text NOT NULL REFERENCES books (isbn),
    borrowed_on date NOT NULL,
    due_on      date NOT NULL,
    returned_on date
);

CREATE TABLE notices (
    loan_id bigint      NOT NULL REFERENCES loans (id),
    kind    text        NOT NULL,
    sent_at timestamptz NOT NULL,
    PRIMARY KEY (loan_id, kind)
);
