/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundlable;
import com.watabou.utils.Bundle;
import com.watabou.utils.SparseArray;

public class TargetedCell extends Image implements Bundlable {

	public int pos;
	public float time;
	//모드: 예고 칸 색 (기본은 원작 빨강, 모드 보스는 저마다 고유한 색)
	public int color = DEFAULT_COLOR;
	public static final int DEFAULT_COLOR = 0xFF4444;

	//모드: 원작 그림이 노랑이라 곱하기만으로는 푸른빛이 나지 않음 → 푸른 예고(대마법사·마도사)는 푸른빛을 더해 제 색으로
	public boolean pure = false;

	public TargetedCell pure(){
		pure = true;
		rm = ((color >> 16) & 0xFF) / 255f;
		gm = ((color >> 8) & 0xFF) / 212f;
		bm = 0;
		ra = ga = 0;
		ba = (color & 0xFF) / 255f;
		return this;
	}

	//모드: 보랏빛처럼 붉은빛과 푸른빛이 함께 있는 빛깔 (검은 테두리까지 같은 빛깔로)
	public TargetedCell tint(){
		pure = true;
		rm = 0.4f * ((color >> 16) & 0xFF) / 255f;
		ra = 0.6f * ((color >> 16) & 0xFF) / 255f;
		gm = 0.5f * ((color >> 8) & 0xFF) / 212f;
		ga = 0.4f * ((color >> 8) & 0xFF) / 255f;
		bm = 0;
		ba = (color & 0xFF) / 255f;
		return this;
	}

	//모드: 한 턴 넘게 남은 예고는 작고 옅게 보이다가, 이번 턴에 터질 때가 되면 번쩍이며 짙어짐
	private boolean far = false;

	public TargetedCell distant(){
		far = time > Actor.now() + 1.01f;
		return this;
	}

	private static final float FAR = 0.3f, FAR_SIZE = 0.67f;

	private float left;

	public static SparseArray<TargetedCell> cells = new SparseArray<>();

	public void reset( int pos, float time ){
		reset( pos, time, DEFAULT_COLOR );
	}

	public void reset( int pos, float time, int color ){
		this.color = color;
		pure = far = false;
		copy(Icons.get(Icons.TARGET));
		origin.set( width/2f );
		camera = null;

		this.pos = pos;
		point( DungeonTilemap.tileToWorld( pos ) );

		hardlight(color);

		left = 1f;
		this.time = time;

		alpha(1f);
		scale.set(1f);

		synchronized (cells) { com.watabou.noosa.LockProbe.at( "TargetedCell.cells", cells );
			cells.put(pos, this);
		}
	}

	//exponent to modify time left with to get alpha and size
	//This number is chosen so we get ~80% size/opacity at 0.6 seconds left
	private static final float SCALE_FACTOR = 0.4368f;

	//realtime remaining to pause at while waiting for actors to resolve
	private static final float PAUSE_TIME = 0.6f;

	@Override
	public void update() {
		left -= Game.elapsed;
		if (far){
			left = 1f;
			if (time <= Actor.now() + 1.01f) far = false;
		} else if (time >= Actor.now()){
			left = Math.max(left, PAUSE_TIME);
		}
		if (far) {
			alpha( FAR );
			scale.set( FAR_SIZE );
		} else if (left > 0) {
			alpha( (float)Math.pow(left, SCALE_FACTOR) );
			scale.set( (float)Math.pow(left, SCALE_FACTOR) );
		} else {
			time = 0;
			synchronized (cells) { com.watabou.noosa.LockProbe.at( "TargetedCell.cells", cells );
				cells.remove(pos);
			}
			killAndErase();
		}
	}

	//모드: 겨누던 공격이 거두어졌을 때 바닥의 표시도 함께 지움
	public static void clear(){
		synchronized (cells){ com.watabou.noosa.LockProbe.at( "TargetedCell.cells", cells );
			for (TargetedCell c : cells.valueList()){
				c.time = 0;
			}
		}
	}

	public static void fixTime(float min){
		synchronized (cells){ com.watabou.noosa.LockProbe.at( "TargetedCell.cells", cells );
			for (TargetedCell c : cells.valueList()){
				c.time -= min;
			}
		}
	}

	private static final String POS = "pos";
	private static final String COLOR = "color";
	private static final String TIME = "time";

	@Override
	public void storeInBundle(Bundle bundle) {
		bundle.put(POS, pos);
		bundle.put(TIME, time);
		bundle.put(COLOR, color);
	}

	@Override
	public void restoreFromBundle(Bundle bundle) {
		pos = bundle.getInt(POS);
		time = bundle.getInt(TIME);
		color = bundle.contains(COLOR) ? bundle.getInt(COLOR) : DEFAULT_COLOR;
	}

}
