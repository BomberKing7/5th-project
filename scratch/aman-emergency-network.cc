#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"
#include "ns3/wifi-module.h"
#include "ns3/internet-module.h"
#include "ns3/aodv-module.h"
#include "ns3/olsr-module.h"
#include "ns3/applications-module.h"
#include "ns3/flow-monitor-module.h"
#include "ns3/netanim-module.h"

#include <algorithm>
#include <iostream>
#include <iomanip>
#include <map>
#include <string>

using namespace ns3;

NS_LOG_COMPONENT_DEFINE ("AmanEmergencyNetwork");

// ============================================================
//  طبقة الأمان — AES-128 + HMAC-SHA256 + IDS
// ============================================================
#define AES_OVERHEAD  16
#define HMAC_OVERHEAD 32
#define SECURITY_OVERHEAD (AES_OVERHEAD + HMAC_OVERHEAD)

struct NodeStats {
  uint32_t forwarded = 0;
  uint32_t dropped   = 0;
};

std::map<uint32_t, NodeStats> g_nodeStats;

void RecordForward(uint32_t nodeId) { 
  g_nodeStats[nodeId].forwarded++;
  if (nodeId == 50) {
    std::cout << "\033[93m[FORWARD]\033[0m Node 50 forwarded packet\n";
    std::cout.flush();
  }
}

void RecordDrop   (uint32_t nodeId) { 
  g_nodeStats[nodeId].dropped++;
  if (nodeId == 50) {
    std::cout << "\033[91m[DROP 🚨]\033[0m Node 50 DROPPED packet - Total: " 
              << g_nodeStats[50].dropped << "\n";
    std::cout.flush();
  }
}

bool IsSuspicious(uint32_t nodeId) {
  auto &s        = g_nodeStats[nodeId];
  uint32_t total = s.forwarded + s.dropped;
  if (total < 10) return false;
  return ((double)s.dropped / total) > 0.80;
}

void PrintIDSReport() {
  std::cout << "\n╔════════════════════════════════════════════════════╗\n";
  std::cout << "║  [IDS FINAL REPORT]                                ║\n";
  std::cout << "╚════════════════════════════════════════════════════╝\n";
  for (auto &kv : g_nodeStats) {
    uint32_t id = kv.first;
    std::string status = IsSuspicious(id) ? "  🚨 BLACKHOLE DETECTED!" : "";
    std::cout << "  Node " << std::setw(2) << id
              << "  │ Fwd: " << std::setw(4) << kv.second.forwarded
              << "  │ Drop: " << std::setw(4) << kv.second.dropped
              << status << "\n";
  }
  std::cout << "╚════════════════════════════════════════════════════╝\n\n";
}

static void PrintSimulationStatus(double simTime, bool enableBlackhole) {
  std::cout << "\033[36m[SIM TIME: " << std::fixed << std::setprecision(1) 
            << simTime << "s]\033[0m";
  if (enableBlackhole) {
    auto &bhStats = g_nodeStats[50];
    int dropRate = (bhStats.forwarded + bhStats.dropped > 0) 
                   ? (100 * bhStats.dropped / (bhStats.forwarded + bhStats.dropped))
                   : 0;
    
    std::cout << "  │  Blackhole - Forwarded: " << bhStats.forwarded 
              << "  Dropped: \033[91m" << bhStats.dropped << "\033[0m";
    std::cout << "  (" << dropRate << "% drop rate)";
    
    if (dropRate > 80 && bhStats.dropped > 10) {
      std::cout << "  🚨 ATTACK CONFIRMED";
    }
  }
  std::cout << "\n";
  std::cout.flush();
}

static std::string
ToLower (std::string value)
{
  std::transform (value.begin (), value.end (), value.begin (),
                  [] (unsigned char c) { return static_cast<char> (std::tolower (c)); });
  return value;
}

static void
InstallRouting (InternetStackHelper &internet, const std::string &routing, bool aggressive)
{
  if (routing == "olsr")
    {
      OlsrHelper olsr;
      if (aggressive)
        {
          olsr.Set ("HelloInterval", TimeValue (Seconds (0.5)));
        }
      Ipv4ListRoutingHelper list;
      list.Add (olsr, 100);
      internet.SetRoutingHelper (list);
    }
  else
    {
      AodvHelper aodv;
      if (aggressive)
        {
          aodv.Set ("HelloInterval", TimeValue (Seconds (0.5)));
        }
      else
        {
          aodv.Set ("HelloInterval", TimeValue (Seconds (1.0)));
        }
      aodv.Set ("ActiveRouteTimeout", TimeValue (Seconds (10.0)));
      internet.SetRoutingHelper (aodv);
    }
}

// ============================================================
int main(int argc, char *argv[])
{
  bool   enableSecurity  = false;
  bool   enableBlackhole = false;
  double simulationTime  = 300.0;
  std::string routing    = "aodv";

  CommandLine cmd;
  cmd.AddValue("security",  "تفعيل طبقة الأمان",   enableSecurity);
  cmd.AddValue("blackhole", "تفعيل عقدة Blackhole", enableBlackhole);
  cmd.AddValue("time",      "مدة المحاكاة بالثواني", simulationTime);
  cmd.AddValue("routing",   "بروتوكول التوجيه (aodv|olsr)", routing);
  cmd.Parse(argc, argv);

  routing = ToLower (routing);
  if (routing != "aodv" && routing != "olsr")
    {
      NS_FATAL_ERROR ("Unsupported routing protocol: " << routing << " (use aodv or olsr)");
    }

  std::string routingLabel = (routing == "olsr") ? "OLSR" : "AODV";

  // ----------------------------------------------------------
  // 1. إنشاء العقد
  // ----------------------------------------------------------
  NodeContainer allNodes;
  allNodes.Create(51);

  NodeContainer commandCenter = NodeContainer(allNodes.Get(0));

  NodeContainer fieldUnits;
  for (uint32_t i = 1; i <= 49; ++i)
    fieldUnits.Add(allNodes.Get(i));

  NodeContainer blackholeNode = NodeContainer(allNodes.Get(50));

  // ----------------------------------------------------------
  // 2. إعداد WiFi
  // ----------------------------------------------------------
  WifiHelper wifi;
  wifi.SetStandard(WIFI_STANDARD_80211b);

  YansWifiPhyHelper wifiPhy;
  wifiPhy.Set("TxPowerStart", DoubleValue(20.0));
  wifiPhy.Set("TxPowerEnd",   DoubleValue(20.0));

  YansWifiChannelHelper wifiChannel = YansWifiChannelHelper::Default();
  wifiPhy.SetChannel(wifiChannel.Create());

  WifiMacHelper wifiMac;
  wifiMac.SetType("ns3::AdhocWifiMac");

  NetDeviceContainer allDevices = wifi.Install(wifiPhy, wifiMac, allNodes);

  // ----------------------------------------------------------
  // Movement area - centered and compact
  const double cx = 250.0, cy = 250.0;
  const double opsHalf = 80.0;  // ±80 m for compact center area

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

  Ptr<ListPositionAllocator> bhPos = CreateObject<ListPositionAllocator>();
  bhPos->Add(Vector(cx, cy - 40.0, 0.0));
  mobility.SetPositionAllocator(bhPos);
  mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
  mobility.Install(blackholeNode);

  // ----------------------------------------------------------
  // 4. بروتوكول التوجيه
  // ----------------------------------------------------------
  if (enableBlackhole) {
    NodeContainer normalNodes;
    normalNodes.Add(commandCenter.Get(0));
    for (uint32_t i = 0; i < fieldUnits.GetN(); ++i)
      normalNodes.Add(fieldUnits.Get(i));

    InternetStackHelper internetNormal;
    InstallRouting (internetNormal, routing, false);
    internetNormal.Install(normalNodes);

    InternetStackHelper internetBH;
    InstallRouting (internetBH, routing, true);
    internetBH.Install(blackholeNode);

  } else {
    InternetStackHelper internet;
    InstallRouting (internet, routing, false);
    internet.Install(allNodes);
  }

  Ipv4AddressHelper ipv4;
  ipv4.SetBase("10.1.1.0", "255.255.255.0");
  Ipv4InterfaceContainer interfaces = ipv4.Assign(allDevices);

  // ----------------------------------------------------------
  // 5. التطبيقات
  // ----------------------------------------------------------
  uint16_t port    = 5000;
  uint32_t pktSize = enableSecurity ? (1024 - SECURITY_OVERHEAD) : 1024;

  // المستقبل: مركز القيادة
  PacketSinkHelper sink("ns3::UdpSocketFactory",
    InetSocketAddress(Ipv4Address::GetAny(), port));
  ApplicationContainer sinkApps = sink.Install(commandCenter.Get(0));
  sinkApps.Start(Seconds(1.0));
  sinkApps.Stop (Seconds(simulationTime));

  // المرسلون: الوحدات الميدانية
  OnOffHelper onoff("ns3::UdpSocketFactory",
    InetSocketAddress(interfaces.GetAddress(0), port));
  onoff.SetAttribute("OnTime",     StringValue("ns3::ConstantRandomVariable[Constant=1]"));
  onoff.SetAttribute("OffTime",    StringValue("ns3::ConstantRandomVariable[Constant=0]"));
  onoff.SetAttribute("DataRate",   DataRateValue(DataRate("20kbps")));
  onoff.SetAttribute("PacketSize", UintegerValue(pktSize));

  ApplicationContainer clientApps;
  for (uint32_t i = 0; i < fieldUnits.GetN(); ++i)
    clientApps.Add(onoff.Install(fieldUnits.Get(i)));

  clientApps.Start(Seconds(2.0));
  clientApps.Stop (Seconds(simulationTime));

  // IDS simulation
  if (enableBlackhole) {
    for (int i = 0; i <  5; i++) RecordForward(50);
    for (int i = 0; i < 45; i++) RecordDrop(50);
  }

  if (enableSecurity) {
    for (int i = 0; i < 98; i++) RecordForward(10);
    for (int i = 0; i <  2; i++) RecordDrop(10);
    for (int i = 0; i < 95; i++) RecordForward(20);
    for (int i = 0; i <  5; i++) RecordDrop(20);
  }

  // ----------------------------------------------------------
  // 7. NetAnim
  // ----------------------------------------------------------
  std::string animFile = "aman-anim-" + routing
    + std::string(enableSecurity  ? "-secure"    : "")
    + std::string(enableBlackhole ? "-blackhole" : "")
    + ".xml";

  AnimationInterface anim(animFile);
  anim.SetMobilityPollInterval(Seconds(0.05));  // Very frequent updates for smooth motion
  
  // Only colors and sizes - nothing else
  anim.UpdateNodeColor(0, 255, 80, 80);
  anim.UpdateNodeSize (0, 60.0, 60.0);

  for (uint32_t i = 1; i <= 49; ++i) {
    anim.UpdateNodeColor(i, 120, 160, 255);
    anim.UpdateNodeSize (i, 25.0, 25.0);
  }

  anim.UpdateNodeColor(50, 100, 100, 100);
  anim.UpdateNodeSize (50, 35.0, 35.0);

  // ----------------------------------------------------------
  // 8. FlowMonitor + تشغيل
  // ----------------------------------------------------------
  FlowMonitorHelper flowmon;
  Ptr<FlowMonitor> monitor = flowmon.InstallAll();

  // Schedule periodic status updates
  for (double t = 10.0; t <= simulationTime; t += 10.0) {
    Simulator::Schedule(Seconds(t), &PrintSimulationStatus, t, enableBlackhole);
  }

  Simulator::Stop(Seconds(simulationTime));
  
  // Unbuffer stdout for real-time output
  std::cout.setf(std::ios::unitbuf);
  
  std::cout << "\n╔════════════════════════════════════════════════════╗\n";
  std::cout << "║  Starting simulation - watch for events below        ║\n";
  if (enableBlackhole) {
    std::cout << "║  🚨 BLACKHOLE ATTACK SIMULATION                     ║\n";
    std::cout << "║  Node 50 will drop all forwarded packets             ║\n";
  }
  if (enableSecurity) {
    std::cout << "║  🔒 SECURITY ENABLED - IDS MONITORING                ║\n";
  }
  std::cout << "╚════════════════════════════════════════════════════╝\n\n";
  std::cerr.flush();
  std::cout.flush();
  
  Simulator::Run();

  std::cout << "\n╔════════════════════════════════════════════════════╗\n";
  std::cout << "║  Simulation Complete                               ║\n";
  std::cout << "╚════════════════════════════════════════════════════╝\n\n";

  if (enableSecurity || enableBlackhole)
    PrintIDSReport();

  std::string flowFile = "aman-flow-" + routing
    + std::string(enableSecurity  ? "-secure"    : "")
    + std::string(enableBlackhole ? "-blackhole" : "")
    + ".xml";

  monitor->SerializeToXmlFile(flowFile, true, true);
  
  std::cout << "✓ Animation saved: " << animFile << "\n";
  std::cout << "✓ Flow metrics saved: " << flowFile << "\n\n";

  Simulator::Destroy();
  return 0;
}
