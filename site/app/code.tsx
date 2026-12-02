import { CopyButton } from "./copy-button"

export function Code({ code, copy = true }: { code: string; copy?: boolean }) {
  return (
    <div className="code">
      <pre>
        <code>{code}</code>
      </pre>
      {copy && <CopyButton text={code} />}
    </div>
  )
}
