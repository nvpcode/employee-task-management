/**
 * Chữ cái đại diện cho người dùng. Tên tiếng Việt viết "Họ Đệm Tên" và người ta gọi bằng tên (từ cuối),
 * nên lấy chữ cái đầu của từ cuối; tên rỗng thì trả về dấu "?".
 */
export function getInitial(fullName: string): string {
  const words = fullName.trim().split(/\s+/).filter(Boolean)
  const lastWord = words[words.length - 1]
  return lastWord ? lastWord.charAt(0).toLocaleUpperCase('vi-VN') : '?'
}
