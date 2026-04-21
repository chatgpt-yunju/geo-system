import { useState } from 'react'
import { Card, Form, Input, Switch, Button, message, Tabs, Slider, Select } from 'antd'
import { SaveOutlined, BellOutlined, SafetyOutlined, GlobalOutlined } from '@ant-design/icons'

export default function Settings() {
  const [form] = Form.useForm()
  const [saving, setSaving] = useState(false)
  const [activeTab, setActiveTab] = useState('general')

  const handleSave = async () => {
    setSaving(true)
    setTimeout(() => {
      setSaving(false)
      message.success('设置已保存')
    }, 1000)
  }

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>系统设置</h1>

      <Tabs activeKey={activeTab} onChange={setActiveTab}>
        <Tabs.TabPane tab="基本设置" key="general" icon={<GlobalOutlined />}>
          <Card>
            <Form layout="vertical" form={form}>
              <Form.Item label="系统名称" name="system_name" initialValue="AI GEO 系统">
                <Input />
              </Form.Item>
              <Form.Item label="系统Logo">
                <Button>上传Logo</Button>
              </Form.Item>
              <Form.Item label="时区" name="timezone" initialValue="Asia/Shanghai">
                <Select options={[
                  { value: 'Asia/Shanghai', label: '北京时间 (UTC+8)' },
                  { value: 'Asia/Hong_Kong', label: '香港时间 (UTC+8)' },
                ]} />
              </Form.Item>
              <Form.Item label="语言" name="language" initialValue="zh-CN">
                <Select options={[
                  { value: 'zh-CN', label: '简体中文' },
                  { value: 'en-US', label: 'English' },
                ]} />
              </Form.Item>
            </Form>
          </Card>
        </Tabs.TabPane>

        <Tabs.TabPane tab="投喂设置" key="feed" icon={<GlobalOutlined />}>
          <Card>
            <Form layout="vertical">
              <Form.Item label="默认投喂频率" name="feed_frequency" initialValue={1}>
                <Slider marks={{ 0: '每天', 1: '每周', 2: '每月' }} step={1} max={2} />
              </Form.Item>
              <Form.Item label="投喂时间段" name="feed_time" initialValue={['02:00', '14:00']}>
                <Select mode="tags" placeholder="选择投递时间" />
              </Form.Item>
              <Form.Item label="最大重试次数" name="max_retries" initialValue={3}>
                <Slider min={1} max={10} marks={{ 1: '1次', 5: '5次', 10: '10次' }} />
              </Form.Item>
              <Form.Item label="启用自动投喂" name="auto_feed" valuePropName="checked" initialValue={true}>
                <Switch />
              </Form.Item>
            </Form>
          </Card>
        </Tabs.TabPane>

        <Tabs.TabPane tab="告警设置" key="alert" icon={<BellOutlined />}>
          <Card>
            <Form layout="vertical">
              <Form.Item label="排名下降告警阈值" name="rank_alert_threshold" initialValue={5}>
                <Slider min={1} max={10} marks={{ 1: '1位', 5: '5位', 10: '10位' }} />
              </Form.Item>
              <Form.Item label="通知邮箱" name="notify_email">
                <Input placeholder="输入接收告警的邮箱" />
              </Form.Item>
              <Form.Item label="短信通知" name="sms_notify" valuePropName="checked">
                <Switch />
              </Form.Item>
              <Form.Item label="企业微信通知" name="wechat_notify" valuePropName="checked">
                <Switch />
              </Form.Item>
            </Form>
          </Card>
        </Tabs.TabPane>

        <Tabs.TabPane tab="安全设置" key="security" icon={<SafetyOutlined />}>
          <Card>
            <Form layout="vertical">
              <Form.Item label="API密钥加密存储" name="api_encrypt" valuePropName="checked" initialValue={true}>
                <Switch />
              </Form.Item>
              <Form.Item label="登录超时时间" name="session_timeout" initialValue={30}>
                <Slider min={5} max={120} marks={{ 5: '5分钟', 30: '30分钟', 120: '2小时' }} />
              </Form.Item>
              <Form.Item label="IP白名单">
                <Input.TextArea rows={3} placeholder="每行一个IP地址" />
              </Form.Item>
              <Form.Item label="操作日志保留天数" name="log_retention" initialValue={90}>
                <Slider min={7} max={365} marks={{ 7: '7天', 30: '30天', 90: '90天', 365: '1年' }} />
              </Form.Item>
            </Form>
          </Card>
        </Tabs.TabPane>
      </Tabs>

      <Card style={{ marginTop: 24 }}>
        <Button type="primary" icon={<SaveOutlined />} loading={saving} onClick={handleSave} size="large">
          保存设置
        </Button>
      </Card>
    </div>
  )
}
