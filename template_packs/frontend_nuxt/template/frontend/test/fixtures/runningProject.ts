import { randomUUID } from "node:crypto";

import { z } from "zod";

const projectSchema = z.object({
  BACKEND_URL: z.url(),
  FRONTEND_URL: z.url(),
  BACKEND_PORT: z.string().min(1),
  FRONTEND_PORT: z.string().min(1),
});

/**
 * Zwraca adresy usług w sieci kontenerów i porty hosta, które `docker-compose.yml` projektu podaje usłudze `frontend-test`.
 * Bez którejś z nich test kończy się błędem z nazwą zmiennej, bo nie ma działającego projektu do sprawdzenia.
 */
export function getRunningProject() {
  return projectSchema.parse(process.env);
}

/** Dane rejestracji nowego użytkownika. Email i nazwa są za każdym razem inne, bo konta z poprzednich przebiegów zostają w bazie projektu. */
export function createRegistrationData() {
  const name = `test-${randomUUID()}`;

  return { email: `${name}@example.com`, username: name, password: "Haslo-testowe-123" };
}
