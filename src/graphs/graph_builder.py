from langgraph.graph import START, StateGraph, END
from src.llms.groqllm import GroqLLM
from src.states.blogstate import BlogState
from src.nodes.node import BlogNode

class GraphBuilder:
    def __init__(self,llm):
        self.llm = llm
        self.graph = StateGraph(BlogState)
    
    def build_topic_graph(self):
        """
        Build a graph to generate blogs based on the given topic
        """

        self.blog_node_obj = BlogNode(self.llm)

        self.graph.add_node("title_creation",self.blog_node_obj.title_creation)
        self.graph.add_node("content_generation",self.blog_node_obj.content_generation)

        self.graph.add_edge(START,"title_creation")
        self.graph.add_edge("title_creation","content_generation")
        self.graph.add_edge("content_generation",END)

        return self.graph
    
    def build_language_graph(self):
        """
        Build a graph for blog generation
        """
        self.blog_node_obj = BlogNode(self.llm)

        self.graph.add_node("title_creation",self.blog_node_obj.title_creation)
        self.graph.add_node("content_generation",self.blog_node_obj.content_generation)
        self.graph.add_node("hindi_translation",lambda state: self.blog_node_obj.translation({**state, "current_language":"hindi"}))
        self.graph.add_node("german_translation",lambda state: self.blog_node_obj.translation({**state, "current_language":"german"}))
        self.graph.add_node("route",self.blog_node_obj.route)

        self.graph.add_edge(START,"title_creation")
        self.graph.add_edge("title_creation","content_generation")
        self.graph.add_edge("content_generation","route") 

        self.graph.add_conditional_edges(
            "route",
            self.blog_node_obj.route_decision,
            {
                "Hindi":"hindi_translation",
                "German":"german_translation"
            }
        )
        self.graph.add_edge("hindi_translation",END)
        self.graph.add_edge("german_translation",END)
        return self.graph


    def setup_graph(self,usecase):
        if usecase =="topic":
            self.build_topic_graph()
        if usecase=="language":
            self.build_language_graph()
        
        return self.graph.compile()


#Langgraph studio  
llm = GroqLLM().get_llm()

graph_builder=GraphBuilder(llm)
graph=graph_builder.build_language_graph().compile()