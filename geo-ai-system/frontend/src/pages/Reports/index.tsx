import { useState, useEffect } from 'react'
import { Card, Row, Col, DatePicker, Select, Button, Table, Tag, Statistic } from 'antd'
import { DownloadOutlined, FilePdfOutlined, FileExcelOutlined } from '@ant-design/icons'
import { Line, Column } from '@ant-design/charts'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker

interface Report {
  id: number
  enterprise_id: number
  enterprise_name: string
  report_type: string
  start_date: string
  end_date: string
  total_keywords: number
  top3_keywords: number
  total_exposure: number
  avg_rank: number
  created_at: string
}

export default function Reports() {
  const [reports, setReports] = useState<Report[]>([])
  const [loading, setLoading] = useState(false)
  const [dateRange, setDateRange] = useState([dayjs().subtract(7, 'day'), dayjs()])
  const [reportType, setReportType] = useState('weekly')

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = () => {
    setLoading(true)
    const mockReports: Report[] = [
      { id: 1, enterprise_id: 1, enterprise_name: '示例科技', report_type: 'weekly', start_date: '2024-01-08', end_date: '2024-01-14', total_keywords: 15, top3_keywords: 5, total_exposure: 12580, avg_rank: 3.8, created_at: '2024-01-15' },
      { id: 2, enterprise_id: 2, enterprise_name: '创新能源', report_type: 'weekly', start_date: '2024-01-08', end_date: '2024-01-14', total_keywords: 8, top3_keywords: 3, total_exposure: 8920, avg_rank: 4.2, created_at: '2024-01-15' },
      { id: 3, enterprise_id: 1, enterprise_name: '示例科技', report_type: 'monthly', start_date: '2024-01-01', end_date: '2024-01-31', total_keywords: 15, top3_keywords: 4, total_exposure: 56800, avg_rank: 4.1, created_at: '2024-02-01' },
    ]
    setTimeout(() => {
      setReports(mockReports)
      setLoading(false)
    }, 500)
  }

  const trendData = [
    { date: '2024-01-01', exposure: 3200, platform: 'DeepSeek' },
    { date: '2024-01-01', exposure: 2800, platform: '豆包' },
    { date: '2024-01-01', exposure: 3100, platform: '文心一言' },
    { date: '2024-01-08', exposure: 3800, platform: 'DeepSeek' },
    { date: '2024-01-08', exposure: 3200, platform: '豆包' },
    { date: '2024-01-08', exposure: 3500, platform: '文心一言' },
    { date: '2024-01-15', exposure: 4100, platform: 'DeepSeek' },
    { date: '2024-01-15', exposure: 3600, platform: '豆包' },
    { date: '2024-01-15', exposure: 3800, platform: '文心一言' },
  ]

  const lineConfig = {
    data: trendData,
    xField: 'date',
    yField: 'exposure',
    seriesField: 'platform',
    legend: { position: 'top' },
    smooth: true,
    yAxis: { title: { text: '曝光量' } },
  }

  const columns = [
    { title: '企业', dataIndex: 'enterprise_name', key: 'enterprise_name' },
    { title: '类型', dataIndex: 'report_type', key: 'report_type', render: (type: string) => (
      <Tag color={type === 'weekly' ? 'blue' : 'purple'}>{type === 'weekly' ? '周报' : '月报'}</Tag>
    )},
    { title: '统计周期', render: (_: any, record: Report) => `${record.start_date} ~ ${record.end_date}` },
    { title: '关键词数', dataIndex: 'total_keywords', key: 'total_keywords' },
    { title: 'Top3', dataIndex: 'top3_keywords', key: 'top3_keywords' },
    { title: '总曝光', dataIndex: 'total_exposure', key: 'total_exposure' },
    { title: '平均排名', dataIndex: 'avg_rank', key: 'avg_rank' },
    { title: '生成时间', dataIndex: 'created_at', key: 'created_at' },
    {
      title: '操作',
      key: 'action',
      render: () => (
        <Space>
          <Button icon={<FilePdfOutlined />} size="small">PDF</Button>
          <Button icon={<FileExcelOutlined />} size="small">Excel</Button>
        </Space>
      )
    }
  ]

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>数据报表</h1>

      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic title="本周曝光量" value={12580} suffix="+18%" valueStyle={{ color: '#3f8600' }} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="平均排名" value={3.8} suffix="位" precision={1} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="Top3关键词" value={5} suffix="/15" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="覆盖率" value={85} suffix="%" />
          </Card>
        </Col>
      </Row>

      <Card style={{ marginBottom: 24 }}>
        <div style={{ marginBottom: 16 }}>
          <RangePicker
            value={dateRange}
            onChange={(dates) => dates && setDateRange([dates[0]!, dates[1]!])}
            style={{ marginRight: 16 }}
          />
          <Select
            value={reportType}
            onChange={setReportType}
            options={[
              { value: 'daily', label: '日报' },
              { value: 'weekly', label: '周报' },
              { value: 'monthly', label: '月报' },
            ]}
            style={{ width: 120, marginRight: 16 }}
          />
          <Button type="primary" onClick={fetchData}>生成报表</Button>
        </div>
        <Line {...lineConfig} height={300} />
      </Card>

      <Card title="历史报表" extra={<Button icon={<DownloadOutlined />}>批量导出</Button>}>
        <Table columns={columns} dataSource={reports} loading={loading} rowKey="id" pagination={{ pageSize: 10 }} />
      </Card>
    </div>
  )
}
