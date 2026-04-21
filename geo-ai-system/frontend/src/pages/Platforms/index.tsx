import { useState, useEffect } from 'react'
import { Table, Card, Button, Space, Tag, Modal, Form, Input, InputNumber, Switch, message } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ApiOutlined, CheckCircleOutlined } from '@ant-design/icons'

interface Platform {
  id: number
  name: string
  platform_type: string
  api_base_url: string
  rate_limit: number
  status: boolean
  created_at: string
}

export default function Platforms() {
  const [platforms, setPlatforms] = useState<Platform[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingPlatform, setEditingPlatform] = useState<Platform | null>(null)
  const [form] = Form.useForm()

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = () => {
    setLoading(true)
    const mockPlatforms: Platform[] = [
      { id: 1, name: 'DeepSeek', platform_type: 'deepseek', api_base_url: 'https://api.deepseek.com', rate_limit: 100, status: true, created_at: '2024-01-01' },
      { id: 2, name: '豆包', platform_type: 'doubao', api_base_url: 'https://ark.cn-beijing.volces.com', rate_limit: 60, status: true, created_at: '2024-01-01' },
      { id: 3, name: '文心一言', platform_type: 'wenxin', api_base_url: 'https://qianfan.baidubce.com', rate_limit: 120, status: false, created_at: '2024-01-01' },
    ]
    setTimeout(() => {
      setPlatforms(mockPlatforms)
      setLoading(false)
    }, 500)
  }

  const handleAdd = () => {
    setEditingPlatform(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record: Platform) => {
    setEditingPlatform(record)
    form.setFieldsValue(record)
    setModalVisible(true)
  }

  const handleTest = async (record: Platform) => {
    message.loading(`正在测试 ${record.name} 连接...`, 0)
    setTimeout(() => {
      message.destroy()
      message.success(`${record.name} 连接成功！响应时间: 120ms`)
    }, 1500)
  }

  const handleSubmit = () => {
    form.validateFields().then(values => {
      if (editingPlatform) {
        setPlatforms(platforms.map(p => p.id === editingPlatform.id ? { ...p, ...values } : p))
        message.success('配置更新成功')
      } else {
        const newPlatform: Platform = {
          id: Date.now(),
          ...values,
          created_at: new Date().toISOString()
        }
        setPlatforms([...platforms, newPlatform])
        message.success('平台添加成功')
      }
      setModalVisible(false)
    })
  }

  const getPlatformIcon = (type: string) => {
    const icons: Record<string, string> = {
      deepseek: 'DS',
      doubao: 'DB',
      wenxin: 'WX',
      tongyi: 'TY',
      yuanbao: 'YB'
    }
    return <span style={{ fontWeight: 'bold' }}>{icons[type] || type}</span>
  }

  const columns = [
    { title: '平台', dataIndex: 'name', key: 'name', render: (name: string, record: Platform) => (
      <Space>
        {getPlatformIcon(record.platform_type)}
        {name}
      </Space>
    )},
    { title: 'API地址', dataIndex: 'api_base_url', key: 'api_base_url', ellipsis: true },
    { title: '限流(次/分钟)', dataIndex: 'rate_limit', key: 'rate_limit' },
    { title: '状态', dataIndex: 'status', key: 'status', render: (status: boolean) => (
      <Tag color={status ? 'success' : 'default'}>{status ? '启用' : '禁用'}</Tag>
    )},
    {
      title: '操作',
      key: 'action',
      width: 250,
      render: (_: any, record: Platform) => (
        <Space size="small">
          <Button icon={<CheckCircleOutlined />} size="small" onClick={() => handleTest(record)}>测试</Button>
          <Button icon={<EditOutlined />} size="small" onClick={() => handleEdit(record)}>编辑</Button>
          <Button icon={<DeleteOutlined />} size="small" danger>删除</Button>
        </Space>
      )
    }
  ]

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>平台配置</h1>

      <Card>
        <div style={{ marginBottom: 16 }}>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>添加平台</Button>
        </div>

        <Table columns={columns} dataSource={platforms} loading={loading} rowKey="id" pagination={{ pageSize: 10 }} />
      </Card>

      <Modal title={editingPlatform ? '编辑平台' : '添加平台'} open={modalVisible} onOk={handleSubmit} onCancel={() => setModalVisible(false)} width={600}>
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="平台名称" rules={[{ required: true }]}>
            <Input placeholder="如：DeepSeek" />
          </Form.Item>
          <Form.Item name="platform_type" label="平台类型" rules={[{ required: true }]}>
            <Input placeholder="如：deepseek" />
          </Form.Item>
          <Form.Item name="api_base_url" label="API地址">
            <Input placeholder="https://api.example.com" />
          </Form.Item>
          <Form.Item name="api_key" label="API Key" rules={[{ required: true }]}>
            <Input.Password placeholder="输入API Key" />
          </Form.Item>
          <Form.Item name="rate_limit" label="限流设置" initialValue={100}>
            <InputNumber min={1} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="status" label="启用状态" valuePropName="checked" initialValue={true}>
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
