// Fixture for the axis-validate worked example (assets/review-example.json).
// The defects in this file are deliberate. The example review cites them by line.
// If you edit this file, re-check every citation in review-example.json.

import { hashPassword, signToken, verifyToken } from "./crypto-helpers";

interface User {
  id: string;
  passwordSalt: string;
  passwordHash: string;
  department?: string;
  manager?: string;
}

interface Session {
  token: string;
  userId: string;
  expiresAt: Date;
}

interface UserDirectory {
  findByEmail(email: string): Promise<User | null>;
}

interface SessionStore {
  create(userId: string, token: string): Promise<Session>;
}

async function authenticate(
  email: string,
  password: string,
  users: UserDirectory,
  store: SessionStore
): Promise<Session | null> {
  const user = await users.findByEmail(email);
  if (!user) {
    return null;
  }
  if (hashPassword(password, user.passwordSalt) !== user.passwordHash) {
    return null;
  }
  const token = generateToken(user);
  return store.create(user.id, token);
}

function generateToken(user: User): string {
  const claims = {
    sub: user.id,
    dept: user.department,
    mgr: user.manager
  };
  return signToken(claims);
}

function readSubject(token: string): string {
  return verifyToken(token).sub;
}

export { authenticate, generateToken, readSubject };
export type { User, Session, UserDirectory, SessionStore };
