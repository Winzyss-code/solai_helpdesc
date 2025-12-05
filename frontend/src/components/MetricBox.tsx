interface Props {
  label: string;
  value: string | number;
}

const MetricBox = ({ label, value }: Props) => (
  <div className="bg-white border rounded p-4 shadow-sm">
    <div className="text-sm text-gray-500">{label}</div>
    <div className="text-2xl font-bold">{value}</div>
  </div>
);

export default MetricBox;




