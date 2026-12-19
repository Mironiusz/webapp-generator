/** Użytkownik w kształcie, który zwraca API. */
export interface User {
  id: number;
  username: string | null;
  email: string;
  is_active: boolean;
}

/** Odpowiedź na udane logowanie. */
export interface AccessToken {
  access_token: string;
  token_type: "bearer";
}
