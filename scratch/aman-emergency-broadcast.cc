#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/aodv-module.h"
#include "ns3/applications-module.h"
#include "ns3/flow-monitor-module.h"

#include <iostream>
#include <string>

using namespace ns3;

NS_LOG_COMPONENT_DEFINE ("AmanEmergencyBroadcast");

// ============================================================
//  محاكاة بث طوارئ — جميع الوحدات ترسل إلى مركز القيادة
//  سيناريو: ازدحام شبكي عند كارثة (100 وحدة ميدانية)
// ============================================================

int main(int argc, char *argv[])
{
  uint32_t numUnits       = 100;
  double   simulationTime = 120.0;
  double   dataRateKbps   = 32.0;

  CommandLine cmd;
  cmd.AddValue("units", "عدد الوحدات الميدانية", numUnits);
  cmd.AddValue("time",  "مدة المحاكاة بالثواني", simulationTime);
  cmd.AddValue("rate",  "معدل الإرسال kbps", dataRateKbps);
  cmd.Parse(argc, argv);



  NodeContainer allNodes;
  allNodes.Create(numUnits + 1);

  NodeContainer commandCenter = NodeContainer(allNodes.Get(0));
  NodeContainer fieldUnits;
  for (uint32_t i = 1; i <= numUnits; ++i)
    fieldUnits.Add(allNodes.Get(i));

  WifiHelper wifi;
  wifi.SetStandard(WIFI_STANDARD_80211b);

  YansWifiPhyHelper wifiPhy;
  wifiPhy.Set("TxPowerStart", DoubleValue(23.0));
  wifiPhy.Set("TxPowerEnd",   DoubleValue(23.0));

  YansWifiChannelHelper wifiChannel = YansWifiChannelHelper::Default();
  wifiPhy.SetChannel(wifiChannel.Create());

  WifiMacHelper wifiMac;
  wifiMac.SetType("ns3::AdhocWifiMac");
  NetDeviceContainer devices = wifi.Install(wifiPhy, wifiMac, allNodes);

  const double cx = 250.0, cy = 250.0;
  const double opsHalf = 100.0;  // centered, compact area for broadcast

  MobilityHelper mobility;

  Ptr<ListPositionAllocator> ccPos = CreateObject<ListPositionAllocator>();
  ccPos->Add(Vector(cx, cy, 0.0));
  mobility.SetPositionAllocator(ccPos);
  mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
  mobility.Install(commandCenter);

  ObjectFactory pos;
  pos.SetTypeId("ns3::RandomRectanglePositionAllocator");
  pos.Set("X", StringValue("ns3::UniformRandomVariable[Min="
    + std::to_string(cx - opsHalf) + "|Max=" + std::to_string(cx + opsHalf) + "]"));
  pos.Set("Y", StringValue("ns3::UniformRandomVariable[Min="
    + std::to_string(cy - opsHalf) + "|Max=" + std::to_string(cy + opsHalf) + "]"));
  Ptr<PositionAllocator> fieldPos = pos.Create()->GetObject<PositionAllocator>();

  mobility.SetMobilityModel("ns3::RandomWaypointMobilityModel",
    "Speed",             StringValue("ns3::UniformRandomVariable[Min=4.0|Max=8.0]"),
    "Pause",             StringValue("ns3::ConstantRandomVariable[Constant=0.1]"),
    "PositionAllocator", PointerValue(fieldPos));
  mobility.Install(fieldUnits);

  AodvHelper aodv;
  aodv.Set("HelloInterval",      TimeValue(Seconds(1.0)));
  aodv.Set("ActiveRouteTimeout", TimeValue(Seconds(8.0)));

  InternetStackHelper internet;
  internet.SetRoutingHelper(aodv);
  internet.Install(allNodes);

  Ipv4AddressHelper ipv4;
  ipv4.SetBase("10.2.1.0", "255.255.255.0");
  Ipv4InterfaceContainer interfaces = ipv4.Assign(devices);

  uint16_t port = 6000;
  std::ostringstream rateStr;
  rateStr << dataRateKbps << "Kbps";

  PacketSinkHelper sink("ns3::UdpSocketFactory",
    InetSocketAddress(Ipv4Address::GetAny(), port));
  ApplicationContainer sinkApps = sink.Install(commandCenter.Get(0));
  sinkApps.Start(Seconds(1.0));
  sinkApps.Stop(Seconds(simulationTime));

  OnOffHelper onoff("ns3::UdpSocketFactory",
    InetSocketAddress(interfaces.GetAddress(0), port));
  onoff.SetAttribute("OnTime",     StringValue("ns3::ConstantRandomVariable[Constant=1]"));
  onoff.SetAttribute("OffTime",    StringValue("ns3::ConstantRandomVariable[Constant=0]"));
  onoff.SetAttribute("DataRate",   DataRateValue(DataRate(rateStr.str())));
  onoff.SetAttribute("PacketSize", UintegerValue(512));

  ApplicationContainer clients;
  for (uint32_t i = 0; i < fieldUnits.GetN(); ++i)
    {
      ApplicationContainer app = onoff.Install(fieldUnits.Get(i));
      app.Start(Seconds(2.0 + i * 0.05));
      app.Stop(Seconds(simulationTime));
      clients.Add(app);
    }

  FlowMonitorHelper flowmon;
  Ptr<FlowMonitor> monitor = flowmon.InstallAll();

  Simulator::Stop(Seconds(simulationTime));
  Simulator::Run();

  monitor->SerializeToXmlFile("aman-flow-broadcast.xml", true, true);


  Simulator::Destroy();
  return 0;
}
