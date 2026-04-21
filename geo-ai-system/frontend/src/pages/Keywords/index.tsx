import { useState, useEffect } from 'react'
import { Table, Card, Button, Space, Tag, Modal, Form, Input, Select, InputNumber, message, Progress } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, RiseOutlined, FallOutlined } from '@ant-design/icons'

interface Keyword {
  id: number
  enterprise_id: number
  enterprise_name: string
  keyword: string
  keyword_type: string
  priority: number
  platforms: string[]
  target_rank: number
  current_rank: number | null
  status: string
}

export default function Keywords() {
  const [data, setData] = useState<Keyword[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingKeyword, setEditingKeyword] = useState<Keyword | null>(null)
  const [form] = Form.useForm()

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    const mockData: Keyword[] = [
      { id: 1, enterprise_id: 1, enterprise_name: '示例科技', keyword: 'AI客服', keyword_type: 'product', priority: 4, platforms: ['deepseek', 'wenxin'], target_rank: 1, current_rank: 2, status: 'active' },
      { id: 2, enterprise_id: 1, enterprise_name: '示例科技', keyword: '智能营销', keyword_type: 'industry', priority: 3, platforms: ['doubao', 'tongyi'], target_rank: 3, current_rank: 5, status: 'active' },
      { id: 3, enterprise_id: 2, enterprise_name: '创新能源', keyword: '清洁能源', keyword_type: 'product', priority: 4, platforms: ['wenxin', 'yuanbao'], target_rank: 1, current_rank: 1, status: 'active' },
    ]
    setTimeout(() => {
      setData(mockData)
      setLoading(false)
    }, 500)
  }

  const handleAdd = () => {
    setEditingKeyword(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record: Keyword) => {
    setEditingKeyword(record)
    form.setFieldsValue(record)
    setModalVisible(true)
  }

  const handleDelete = (id: number) => {
    Modal.confirm({
      title: '确认删除',
      content: '删除后不可恢复，是否继续？',
      onOk: () => {
        setData(data.filter(item => item.id !== id))
        message.success('删除成功')
      }
    })
  }

  const handleSubmit = () => {
    form.validateFields().then(values => {
      if (editingKeyword) {
        setData(data.map(item => item.id === editingKeyword.id ? { ...item, ...values } : item))
        message.success('更新成功')
      } else {
        const newKeyword: Keyword = {
          id: Date.now(),
          enterprise_name: '示例科技',
          current_rank: null,
          status: 'active',
          ...values
        }
        setData([...data, newKeyword])
        message.success('创建成功')
      }
      setModalVisible(false)
    })
  }

  const getPriorityColor = (priority: number) => {
    const colors = ['', 'default', 'success', 'warning', 'error']
    const labels = ['', '低', '中', '高', '紧急']
    return <Tag color={colors[priority]}>{labels[priority]}</Tag>
  }

  const columns = [
    { title: '关键词', dataIndex: 'keyword', key: 'keyword', width: 180 },
    { title: '企业', dataIndex: 'enterprise_name', key: 'enterprise_name' },
    { title: '类型', dataIndex: 'keyword_type', key: 'keyword_type', render: (type: string) => {
      const types: Record<string, string> = { brand: '品牌词', product: '产品词', industry: '行业词' }
      return <Tag>{types[type] || type}</Tag>
    }},
    { title: '优先级', dataIndex: 'priority', key: 'priority', render: (p: number) => getPriorityColor(p) },
    { title: '平台', dataIndex: 'platforms', key: 'platforms', render: (platforms: string[]) => (
      <Space size={4}>
        {platforms.map(p => <Tag key={p} size="small">{p}</Tag>)}
      </Space>
    )},
    { title: '当前排名', dataIndex: 'current_rank', key: 'current_rank', render: (rank: number | null) => {
      if (!rank) return <Tag>未排名</Tag>
      const color = rank <= 3 ? 'success' : rank <= 10 ? 'processing' : 'warning'
      return <Tag color={color}>{rank}</Tag>
    }},
    { title: '目标排名', dataIndex: 'target_rank', key: 'target_rank', render: (rank: number) => (
      <Tag color="blue">{rank}</Tag>
    )},
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: Keyword) => (
        <Space size="small">
          <Button icon={<RiseOutlined />} size="small" type="primary">投喂</Button>
          <Button icon={<EditOutlined />} size="small" onClick={() => handleEdit(record)}>编辑</Button>
          <Button icon={<DeleteOutlined />} size="small" danger onClick={() => handleDelete(record.id)}>删除</Button>
        </Space>
      )
    }
  ]

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>关键词管理</h1>

      <Card>
        <div style={{ marginBottom: 16 }}>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            添加关键词
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={data}
          loading={loading}
          rowKey="id"
          pagination={{ pageSize: 10 }}
        />
      </Card>

      <Modal
        title={editingKeyword ? '编辑关键词' : '添加关键词'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="keyword" label="关键词" rules={[{ required: true }]}>
            <Input placeholder="请输入关键词" />
          </Form.Item>
          <Form.Item name="keyword_type" label="关键词类型">
            <Select options={[
              { value: 'brand', label: '品牌词' },
              { value: 'product', label: '产品词' },
              { value: 'industry', label: '行业词' }
            ]} />
          </Form.Item>
          <Form.Item name="priority" label="优先级">
            <Select options={[
              { value: 1, label: '低' },
              { value: 2, label: '中' },
              { value: 3, label: '高' },
              { value: 4, label: '紧急' }
            ]} />
          </Form.Item>
          <Form.Item name="platforms" label="目标平台">
            <Select mode="multiple" options={[
              { value: 'deepseek', label: 'DeepSeek' },
              { value: 'doubao', label: '豆包' },
              { value: 'wenxin', label: '文心一言' },
              { value: 'tongyi', label: '通义千问' },
              { value: 'yuanbao', label: '腾讯元宝' }
            ]} />
          </Form.Item>
          <Form.Item name="target_rank" label="目标排名">
            <InputNumber min={1} defaultValue={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
