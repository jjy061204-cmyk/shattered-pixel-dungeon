/*
 * Shattered Pixel Dungeon 모드: 좌우로 넘기는 뽑기 배너
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.ui.Component;
import com.watabou.utils.Point;

//배너 여러 장을 옆으로 이어 붙이고, 그 위를 들여다보는 작은 카메라로 한 장씩 보여 줌
//손가락으로 끌면 따라 움직이고, 놓으면 가까운 배너로 미끄러지듯 맞춰짐 (화살표로도 넘김)
public class GachaCarousel extends Component {

	public interface Listener {
		void onPageChanged( int page );
		void onPageTapped( int page );
	}

	private final Component content;
	private final int pages;
	private final Listener listener;
	private int page;

	private float targetX = 0;
	private boolean settling = false;
	private Touch touch;

	public GachaCarousel( int pages, int start, Listener listener ){
		super();
		this.pages = Math.max( 1, pages );
		this.page = Math.max( 0, Math.min( this.pages - 1, start ) );
		this.listener = listener;

		content = new Component();
		addToBack( content );
		content.camera = new Camera( 0, 0, 1, 1, PixelScene.defaultZoom );
		Camera.add( content.camera );
	}

	@Override
	protected void createChildren() {
		touch = new Touch();
		add( touch );
	}

	//배너 그림은 여기에 (page * width, 0)부터 차례로 넣음
	public Component content(){
		return content;
	}

	public int page(){
		return page;
	}

	public int pages(){
		return pages;
	}

	@Override
	public void destroy() {
		super.destroy();
		Camera.remove( content.camera );
	}

	@Override
	protected void layout() {
		content.setPos( 0, 0 );
		touch.x = x;
		touch.y = y;
		touch.width = width;
		touch.height = height;

		Point p = camera().cameraToScreen( x, y );
		Camera cs = content.camera;
		cs.x = p.x;
		cs.y = p.y;
		cs.resize( (int)width, (int)height );
		//창 크기가 바뀌어 자리만 옮길 때는 넘기던 움직임을 그대로 둠
		if (laidOutW != width){
			laidOutW = width;
			targetX = page * width;
			cs.scroll.set( targetX, 0 );
			settling = false;
		}
	}

	private float laidOutW = -1;

	//다음·이전 배너 (끝에서 넘기면 반대쪽 끝으로)
	public void step( int dir ){
		goTo( ((page + dir) % pages + pages) % pages );
	}

	public void goTo( int np ){
		np = Math.max( 0, Math.min( pages - 1, np ) );
		boolean changed = np != page;
		page = np;
		targetX = page * width;
		settling = true;
		if (changed && listener != null) listener.onPageChanged( page );
	}

	@Override
	public void update() {
		super.update();
		if (settling && !touch.dragging){
			Camera c = content.camera;
			float d = targetX - c.scroll.x;
			if (Math.abs( d ) < 0.4f){
				c.scroll.x = targetX;
				settling = false;
			} else {
				c.scroll.x += d * Math.min( 1f, Game.elapsed * 14f );
			}
		}
	}

	private class Touch extends PointerArea {

		boolean dragging = false;
		private float startScroll;
		private final float threshold;

		Touch(){
			super( 0, 0, 0, 0 );
			threshold = PixelScene.defaultZoom * 5;
		}

		@Override
		protected void onPointerDown( PointerEvent event ) {
			dragging = false;
			startScroll = content.camera.scroll.x;
		}

		@Override
		protected void onDrag( PointerEvent event ) {
			float dx = event.current.x - event.start.x;
			if (!dragging && Math.abs( dx ) > threshold){
				dragging = true;
				settling = false;
			}
			if (dragging){
				Camera c = content.camera;
				float nx = startScroll - dx / c.zoom;
				float max = (pages - 1) * width;
				//양 끝 너머로는 조금만 끌려감
				if (nx < 0)   nx = nx * 0.3f;
				if (nx > max) nx = max + (nx - max) * 0.3f;
				c.scroll.x = nx;
			}
		}

		@Override
		protected void onPointerUp( PointerEvent event ) {
			if (dragging){
				dragging = false;
				float moved = (event.current.x - event.start.x) / content.camera.zoom;
				int np = page;
				if (moved < -width * 0.15f)     np = page + 1;
				else if (moved > width * 0.15f) np = page - 1;
				goTo( np );
				settling = true;
				//끈 것은 누른 것으로 치지 않음
				curEvent = null;
			}
		}

		@Override
		protected void onClick( PointerEvent event ) {
			if (listener != null) listener.onPageTapped( page );
		}
	}
}
