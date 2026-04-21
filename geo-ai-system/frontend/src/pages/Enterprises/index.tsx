import { useState, useEffect } from 'react'
import { Table, Card, Button, Space, Tag, Modal, Form, Input, message } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, BarChartOutlined } from '@ant-design/icons'

interface Enterprise {
  id: number
  name: string
  industry: string
  description: string
  website: string
  contact_name: string
  contact_phone: string
  status: boolean
  total_keywords: number
  avg_rank: number
}

export default function Enterprises() {
  const [data, setData] = useState<Enterprise[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingEnterprise, setEditingEnterprise] = useState<Enterprise | null>(null)
  const [form] = Form.useForm()

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    // 模拟数据
    const mockData: Enterprise[] = [
      { id: 1, name: '示例科技有限公司', industry: '互联网', description: 'AI解决方案提供商', website: 'https://example.com', contact_name: '张三', contact_phone: '13800138000', status: true, total_keywords: 12, avg_rank: 3.5 },
      { id: 2, name: '创新能源科技', industry: '新能源', description: '清洁能源解决方案', website: 'https://energy.com', contact_name: '李四', contact_phone: '13900139000', status: true, total_keywords: 8, avg_rank: 4.2 },
      { id: 3, name: '智能物流集团', industry: '物流', description: '智慧物流平台', website: 'https://logistics.com', contact_name: '王五', contact_phone: '13700137000', status: false, total_keywords: 15, avg_rank: 2.8 },
    ]
    setTimeout(() => {
      setData(mockData)
      setLoading(false)
    }, 500)
  }

  const handleAdd = () => {
    setEditingEnterprise(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record: Enterprise) => {
    setEditingEnterprise(record)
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
      if (editingEnterprise) {
        setData(data.map(item => item.id === editingEnterprise.id ? { ...item, ...values } : item))
        message.success('更新成功')
      } else {
        const newEnterprise: Enterprise = {
          id: Date.now(),
          ...values,
          status: true,
          total_keywords: 0,
          avg_rank: 0
        }
        setData([...data, newEnterprise])
        message.success('创建成功')
      }
      setModalVisible(false)
    })
  }

  const columns = [
    { title: '企业名称', dataIndex: 'name', key: 'name', width: 200 },
    { title: '所属行业', dataIndex: 'industry', key: 'industry' },
    { title: '官网', dataIndex: 'website', key: 'website', render: (url: string) => <a href={url} target="_blank" rel="noopener noreferrer">{url}</a> },
    { title: '联系', dataIndex: 'contact_name', key: 'contact_name' },
    { title: '关键词数', dataIndex: 'total_keywords', key: 'total_keywords', sorter: (a: Enterprise, b: Enterprise) => a.total_keywords - b.total_keywords },
    { title: '平均排名', dataIndex: 'avg_rank', key: 'avg_rank', sorter: (a: Enterprise, b: Enterprise) => a.avg_rank - b.avg_rank },
    { title: '状态', dataIndex: 'status', key: 'status', render: (status: boolean) => <Tag color={status ? 'success' : 'default'}>{status ? '启用' : '禁用'}</Tag> },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_: any, record: Enterprise) => (
        <Space size="small">
          <Button icon={<EditOutlined />} size="small" onClick={() => handleEdit(record)}>编辑</Button>
          <Button icon={<BarChartOutlined />} size="small">统计</Button>
          <Button icon={<DeleteOutlined />} size="small" danger onClick={() => handleDelete(record.id)}>删除</Button>
        </Space>
      )
    }
  ]

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>企业管理</h1>

      <Card>
        <div style={{ marginBottom: 16 }}>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            添加企业
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={data}
          loading={loading}
          rowKey="id"
          pagination={{ pageSize: 10, showSizeChanger: true }}
        />
      </Card>

      <Modal
        title={editingEnterprise ? '编辑企业' : '添加企业'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="企业名称" rules={[{ required: true, message: '请输入企业名称' }]}>
            <Input placeholder="请输入企业名称" />
          </Form.Item>
          <Form.Item name="industry" label="所属行业">
            <Input placeholder="请输入所属行业" />
          </Form.Item>
          <Form.Item name="description" label="企业简介">
            <Input.TextArea rows={3} placeholder="请输入企业简介" />
          </Form.Item>
          <Form.Item name="website" label="官网地址">
            <Input placeholder="https://example.com" />
          </Form.Item>
          <Form.Item name="contact_name" label="联系人">
            <Input placeholder="请输入联系人姓名" />
          </Form.Item>
          <Form.Item name="contact_phone" label="联系电话">
            <Input placeholder="请输入联系电话" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
