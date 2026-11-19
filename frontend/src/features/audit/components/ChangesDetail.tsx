import { fieldLabel, toChangeRows } from '../labels'

/**
 * Chi tiết thay đổi của một dòng audit dạng bảng nhỏ "Trường / Từ / Thành", không đổ JSON thô.
 * Màn rộng dùng bảng; điện thoại xếp mỗi trường một khối để không phải cuộn ngang.
 */
export function ChangesDetail({ changes }: { changes: Record<string, unknown> }) {
  const rows = toChangeRows(changes)
  if (rows.length === 0) return <p className="text-meta text-ink-muted">Không có chi tiết thay đổi.</p>

  return (
    <>
      <table className="hidden w-full text-left text-meta sm:table">
        <thead className="text-ink-muted">
          <tr>
            <th scope="col" className="w-1/4 py-1.5 pr-3 font-semibold">Trường</th>
            <th scope="col" className="w-[37.5%] py-1.5 pr-3 font-semibold">Từ</th>
            <th scope="col" className="w-[37.5%] py-1.5 font-semibold">Thành</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.field} className="border-t border-line align-top">
              <th scope="row" className="py-1.5 pr-3 font-medium text-ink">{fieldLabel(row.field)}</th>
              <td className="break-words py-1.5 pr-3 text-ink-muted">{row.from}</td>
              <td className="break-words py-1.5 font-medium text-ink">{row.to}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <dl className="flex flex-col gap-3 sm:hidden">
        {rows.map((row) => (
          <div key={row.field} className="text-meta">
            <dt className="font-medium text-ink">{fieldLabel(row.field)}</dt>
            <dd className="mt-0.5 break-words text-ink-muted">
              Từ: {row.from}
              <br />
              <span className="font-medium text-ink">Thành: {row.to}</span>
            </dd>
          </div>
        ))}
      </dl>
    </>
  )
}
