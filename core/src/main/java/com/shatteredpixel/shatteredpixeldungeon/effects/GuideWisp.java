package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.PointF;

import java.util.List;

//인도자의 랜턴에서 떨어져 나와 길을 앞장서는 불씨 (유물수집가). 지나간 칸의 안개를 차례로 걷음
public class GuideWisp extends Group {

	private static final float SPEED = 22f;   //1초에 지나는 칸

	private final int[] cells;
	private final Emitter spark = new Emitter();
	private float gone = 0;
	private int shown = 0;

	private GuideWisp( int from, List<Integer> path ){
		cells = new int[path.size() + 1];
		cells[0] = from;
		for (int i = 0; i < path.size(); i++) cells[i + 1] = path.get( i );
		add( spark );
		place();
		spark.pour( MagicMissile.WhiteParticle.YELLOW, 0.012f );
	}

	public static void fly( int from, List<Integer> path ){
		GameScene.effectGizmo( new GuideWisp( from, path ) );
	}

	private void place(){
		int i = Math.min( cells.length - 1, (int) gone );
		PointF a = DungeonTilemap.tileCenterToWorld( cells[i] ), b = DungeonTilemap.tileCenterToWorld( cells[Math.min( cells.length - 1, i + 1 )] );
		float t = Math.min( 1f, gone - i );
		spark.pos( a.x + (b.x - a.x) * t - 1, a.y + (b.y - a.y) * t - 5 + 2f * (float) Math.sin( gone * 0.9f ), 2, 2 );
	}

	@Override
	public void update(){
		super.update();
		gone += SPEED * Game.elapsed;
		while (shown < cells.length && shown <= gone) GameScene.updateFog( cells[shown++], 2 );
		if (gone >= cells.length - 1){
			spark.on = false;
			if (gone >= cells.length - 1 + SPEED) killAndErase();
			return;
		}
		place();
	}

	@Override
	public boolean isVisible(){
		return visible;
	}
}
