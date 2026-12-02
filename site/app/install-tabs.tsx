import { Tabs, TabsList, TabsPanel, TabsTab } from "@ui-sdk/react/tabs"
import { Code } from "./code"
import { installs } from "./content"

export function InstallTabs() {
  return (
    <Tabs defaultValue="claude" className="tabs">
      <TabsList aria-label="Install with" className="tab-list">
        {installs.map((i) => (
          <TabsTab key={i.id} value={i.id} className="tab">
            {i.label}
          </TabsTab>
        ))}
      </TabsList>
      {installs.map((i) => (
        <TabsPanel key={i.id} value={i.id} className="tab-panel">
          <Code code={i.code} />
          <p className="muted">{i.note}</p>
        </TabsPanel>
      ))}
    </Tabs>
  )
}
