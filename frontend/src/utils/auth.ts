const TOKEN_KEY = 'access_token'

/** Хранение JWT: localStorage (вариант курса; см. слайды ПЗ 13 о trade-off'ах). */
export const authStorage = {
  getToken: (): string | null => localStorage.getItem(TOKEN_KEY),
  setToken: (token: string): void => localStorage.setItem(TOKEN_KEY, token),
  removeToken: (): void => localStorage.removeItem(TOKEN_KEY),
}
